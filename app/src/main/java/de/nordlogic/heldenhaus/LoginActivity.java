package de.nordlogic.heldenhaus;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.CookieManager;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebStorage;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.util.UUID;

/** Zeigt die echte Anmeldeseite von Home Assistant, ohne Zugriff auf die App. */
public final class LoginActivity extends Activity {
    private String adresse;
    private final String zustand = UUID.randomUUID().toString();
    private boolean fertig;
    private WebView web;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        adresse = getIntent().getStringExtra("adresse");
        if (adresse == null || !adresse.startsWith("https://")) {
            finish();
            return;
        }
        web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (!r.isForMainFrame()) return false;
                if (u.toString().startsWith(adresse + Konto.RUECKWEG)) {
                    if (zustand.equals(u.getQueryParameter("state")) && u.getQueryParameter("code") != null) {
                        einloesen(u.getQueryParameter("code"));
                    } else {
                        ende("Die Anmeldung hat nicht geklappt.");
                    }
                    return true;
                }
                return !"https".equals(u.getScheme());
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame() && !fertig) ende("Home Assistant ist unter dieser Adresse nicht erreichbar.");
            }
        });
        FrameLayout rahmen = new FrameLayout(this);
        rahmen.setBackgroundColor(getColor(R.color.tief));
        rahmen.addView(web);
        Rand.freihalten(rahmen);
        setContentView(rahmen);
        web.loadUrl(adresse + "/auth/authorize?response_type=code&client_id="
                + Uri.encode(Konto.clientId(adresse)) + "&redirect_uri="
                + Uri.encode(adresse + Konto.RUECKWEG) + "&state=" + zustand);
    }

    private void einloesen(String code) {
        if (fertig) return;
        fertig = true;
        new Thread(() -> {
            try {
                new Konto(this).einloesen(adresse, code);
                runOnUiThread(() -> {
                    aufraeumen();
                    setResult(RESULT_OK);
                    finish();
                });
            } catch (Exception e) {
                runOnUiThread(() -> ende("Die Anmeldung hat nicht geklappt. Bitte versuch es noch einmal."));
            }
        }).start();
    }

    /** Auf dem Gerät soll keine zweite Anmeldung im Browserspeicher liegen bleiben. */
    private void aufraeumen() {
        CookieManager.getInstance().removeAllCookies(null);
        WebStorage.getInstance().deleteOrigin(adresse);
    }

    private void ende(String text) {
        fertig = true;
        Toast.makeText(this, text, Toast.LENGTH_LONG).show();
        finish();
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
