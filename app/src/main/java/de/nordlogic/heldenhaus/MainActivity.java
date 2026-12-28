package de.nordlogic.heldenhaus;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.HapticFeedbackConstants;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.window.OnBackInvokedDispatcher;

import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Zeigt die mitgelieferte Oberfläche. Fremde Seiten lädt dieses Fenster nie. */
public final class MainActivity extends Activity {
    private static final String HEIM = "https://heldenhaus.invalid/";
    private static final int ANMELDUNG = 1;
    private final ExecutorService arbeit = Executors.newSingleThreadExecutor();
    private Konto konto;
    private WebView web;
    private WebView druck;
    private Aufkleber aufkleber;
    private String gescannt;

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        konto = new Konto(this);
        aufkleber = new Aufkleber(this, this::js);
        gescannt = b == null ? Aufkleber.aus(getIntent()) : null;
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.tief));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(Math.min(130, Math.round(100 * getResources().getConfiguration().fontScale)));
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                return datei(r.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return !r.getUrl().toString().startsWith(HEIM);
            }
        });
        web.addJavascriptInterface(new Bruecke(), "Nativ");
        FrameLayout rahmen = new FrameLayout(this);
        rahmen.setBackgroundColor(getColor(R.color.tief));
        rahmen.addView(web);
        Rand.freihalten(rahmen);
        setContentView(rahmen);
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                    OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::zurueck);
        }
        web.loadUrl(HEIM + "index.html");
    }

    private WebResourceResponse datei(Uri u) {
        String pfad = u.getPath() == null ? "" : u.getPath().substring(1);
        if (u.toString().startsWith(HEIM) && !pfad.contains("..")) {
            try {
                String art = pfad.endsWith(".html") ? "text/html" : pfad.endsWith(".js") ? "text/javascript"
                        : pfad.endsWith(".css") ? "text/css" : "font/woff2";
                return new WebResourceResponse(art, "utf-8", getAssets().open(pfad));
            } catch (IOException nichtDa) {
                // fällt auf die leere Antwort unten zurück
            }
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Nicht da", null,
                new ByteArrayInputStream(new byte[0]));
    }

    /** Legt das Jahrbuch in den Druckdialog. Dort lässt es sich auch als PDF sichern. */
    private void drucke(String seiten, String name) {
        druck = new WebView(this);
        druck.getSettings().setAllowFileAccess(false);
        druck.getSettings().setAllowContentAccess(false);
        druck.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                return datei(r.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return true;
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                if (isFinishing() || isDestroyed()) return;
                getSystemService(PrintManager.class).print(name, v.createPrintDocumentAdapter(name),
                        new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A5).build());
            }
        });
        druck.loadDataWithBaseURL(HEIM, seiten, "text/html", "utf-8", null);
    }

    private void js(String s) {
        runOnUiThread(() -> web.evaluateJavascript(s, null));
    }

    private void zurueck() {
        web.evaluateJavascript("window.zurueck&&window.zurueck()", r -> {
            if (!"true".equals(r)) finish();
        });
    }

    @SuppressLint("GestureBackNavigation")
    @Override
    public void onBackPressed() {
        zurueck();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        js("window.aufgewacht&&window.aufgewacht()");
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        String zahl = Aufkleber.aus(i);
        if (zahl != null) js("window.aufkleber('" + zahl + "')");
    }

    @Override
    protected void onPause() {
        aufkleber.stopp();
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        arbeit.shutdown();
        web.destroy();
        super.onDestroy();
    }

    @Override
    protected void onActivityResult(int code, int ergebnis, Intent i) {
        super.onActivityResult(code, ergebnis, i);
        if (code == ANMELDUNG && ergebnis == RESULT_OK) {
            konto = new Konto(this);
            js("window.angemeldet()");
        }
    }

    /** Das Wenige, was die Oberfläche vom Handy braucht. */
    private final class Bruecke {
        @JavascriptInterface
        public String konfig() throws JSONException {
            return new JSONObject().put("adresse", konto.adresse()).put("angemeldet", konto.angemeldet()).toString();
        }

        @JavascriptInterface
        public void anmelden(String adresse) {
            runOnUiThread(() -> startActivityForResult(
                    new Intent(MainActivity.this, LoginActivity.class).putExtra("adresse", adresse), ANMELDUNG));
        }

        @JavascriptInterface
        public void abmelden() {
            konto.abmelden();
        }

        @JavascriptInterface
        public void token() {
            arbeit.execute(() -> {
                String t = null;
                String fehler = "netz";
                try {
                    t = konto.zugriff();
                } catch (Konto.Abgemeldet e) {
                    fehler = "abgemeldet";
                } catch (Exception e) {
                    // bleibt "netz", die Oberfläche versucht es später erneut
                }
                js("window.__token(" + (t == null ? "null" : JSONObject.quote(t)) + ",'" + fehler + "')");
            });
        }

        @JavascriptInterface
        public void brumm() {
            runOnUiThread(() -> web.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS));
        }

        @JavascriptInterface
        public void drucke(String seiten, String name) {
            runOnUiThread(() -> MainActivity.this.drucke(seiten, name));
        }

        @JavascriptInterface
        public String nfc() {
            return aufkleber.zustand();
        }

        @JavascriptInterface
        public void schreibe(String zahl) {
            runOnUiThread(() -> aufkleber.schreibe(zahl));
        }

        @JavascriptInterface
        public void schreibStopp() {
            runOnUiThread(() -> aufkleber.stopp());
        }

        /** Der Aufkleber, mit dem die App gerade gestartet wurde. Nur einmal abholbar. */
        @JavascriptInterface
        public synchronized String wartend() {
            String z = gescannt;
            gescannt = null;
            return z == null ? "" : z;
        }

        /** Neuer Stand für das Widget; leer heißt: abgemeldet. */
        @JavascriptInterface
        public void widget(String stand) {
            Widget.merke(MainActivity.this, stand);
        }

        @JavascriptInterface
        public String version() {
            return BuildConfig.VERSION_NAME;
        }
    }
}
