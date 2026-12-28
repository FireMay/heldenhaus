package de.nordlogic.heldenhaus;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/** Zugang zu Home Assistant. Das Passwort sieht die App nie, der Schlüssel liegt verschlüsselt. */
final class Konto {
    static final String RUECKWEG = "/heldenhaus/angemeldet";
    private static final String ALIAS = "heldenhaus_zugang";

    /** Der Zugang wurde in Home Assistant entzogen. */
    static final class Abgemeldet extends IOException { }

    private final SharedPreferences daten;
    private String zugriff;
    private long gueltigBis;

    Konto(Context c) {
        daten = c.getApplicationContext().getSharedPreferences("konto", Context.MODE_PRIVATE);
    }

    String adresse() { return daten.getString("adresse", ""); }

    boolean angemeldet() { return daten.contains("schluessel"); }

    static String clientId(String adresse) { return adresse + "/"; }

    /** Tauscht den einmaligen Code nach der Anmeldung gegen den dauerhaften Zugang. */
    synchronized void einloesen(String adresse, String code) throws Exception {
        JSONObject a = post(adresse + "/auth/token", "grant_type=authorization_code&code=" + enc(code)
                + "&client_id=" + enc(clientId(adresse)));
        daten.edit().putString("adresse", adresse)
                .putString("schluessel", verschluesseln(a.getString("refresh_token"))).commit();
        uebernehmen(a);
    }

    synchronized String zugriff() throws Exception {
        if (!angemeldet()) throw new Abgemeldet();
        if (zugriff != null && System.currentTimeMillis() < gueltigBis) return zugriff;
        String schluessel;
        try {
            schluessel = entschluesseln(daten.getString("schluessel", ""));
        } catch (java.security.GeneralSecurityException | IllegalArgumentException e) {
            throw new Abgemeldet();
        }
        uebernehmen(post(adresse() + "/auth/token", "grant_type=refresh_token&refresh_token=" + enc(schluessel)
                + "&client_id=" + enc(clientId(adresse()))));
        return zugriff;
    }

    /** Vergisst den Zugang hier und meldet ihn auch in Home Assistant ab. */
    synchronized void abmelden() {
        final String adresse = adresse();
        final String verschluesselt = daten.getString("schluessel", null);
        daten.edit().remove("schluessel").commit();
        zugriff = null;
        if (verschluesselt == null) return;
        new Thread(() -> {
            try {
                post(adresse + "/auth/revoke", "token=" + enc(entschluesseln(verschluesselt)));
            } catch (Exception ignoriert) {
                // Ohne Netz bleibt der Eintrag in HA stehen und lässt sich dort im Profil entfernen.
            }
        }).start();
    }

    private void uebernehmen(JSONObject a) throws Exception {
        zugriff = a.getString("access_token");
        gueltigBis = System.currentTimeMillis() + (a.optLong("expires_in", 1800) - 60) * 1000;
    }

    private static String enc(String s) throws IOException { return URLEncoder.encode(s, "UTF-8"); }

    private static JSONObject post(String ziel, String inhalt) throws Exception {
        HttpURLConnection v = (HttpURLConnection) new URL(ziel).openConnection();
        try {
            v.setInstanceFollowRedirects(false);
            v.setConnectTimeout(15000);
            v.setReadTimeout(15000);
            v.setDoOutput(true);
            v.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
            v.getOutputStream().write(inhalt.getBytes(StandardCharsets.UTF_8));
            int status = v.getResponseCode();
            String text = lesen(status < 400 ? v.getInputStream() : v.getErrorStream());
            if (status == 400 && text.contains("invalid_grant") || status == 403 && text.contains("access_denied")) {
                throw new Abgemeldet();
            }
            if (status != 200) throw new IOException("HTTP " + status);
            return new JSONObject(text.trim().isEmpty() ? "{}" : text);
        } finally {
            v.disconnect();
        }
    }

    /** Liest den Zustand eines Sensors. Gibt null zurück, wenn es ihn nicht gibt. */
    JSONObject sensor(String name) throws Exception {
        HttpURLConnection v = (HttpURLConnection) new URL(adresse() + "/api/states/" + name).openConnection();
        try {
            v.setInstanceFollowRedirects(false);
            v.setConnectTimeout(8000);
            v.setReadTimeout(8000);
            v.setRequestProperty("Authorization", "Bearer " + zugriff());
            int status = v.getResponseCode();
            if (status == 404) return null;
            if (status != 200) throw new IOException("HTTP " + status);
            return new JSONObject(lesen(v.getInputStream()));
        } finally {
            v.disconnect();
        }
    }

    private static String lesen(InputStream ein) throws IOException {
        if (ein == null) return "";
        ByteArrayOutputStream aus = new ByteArrayOutputStream();
        byte[] puffer = new byte[4096];
        for (int n; (n = ein.read(puffer)) > 0; ) aus.write(puffer, 0, n);
        return new String(aus.toByteArray(), StandardCharsets.UTF_8);
    }

    private static SecretKey tresor() throws Exception {
        KeyStore k = KeyStore.getInstance("AndroidKeyStore");
        k.load(null);
        if (k.containsAlias(ALIAS)) return (SecretKey) k.getKey(ALIAS, null);
        KeyGenerator g = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        g.init(new KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());
        return g.generateKey();
    }

    private static String verschluesseln(String klar) throws Exception {
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.ENCRYPT_MODE, tresor());
        return Base64.encodeToString(c.getIV(), Base64.NO_WRAP) + ":"
                + Base64.encodeToString(c.doFinal(klar.getBytes(StandardCharsets.UTF_8)), Base64.NO_WRAP);
    }

    private static String entschluesseln(String geheim) throws Exception {
        String[] t = geheim.split(":");
        if (t.length != 2) throw new IllegalArgumentException();
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.DECRYPT_MODE, tresor(), new GCMParameterSpec(128, Base64.decode(t[0], Base64.NO_WRAP)));
        return new String(c.doFinal(Base64.decode(t[1], Base64.NO_WRAP)), StandardCharsets.UTF_8);
    }
}
