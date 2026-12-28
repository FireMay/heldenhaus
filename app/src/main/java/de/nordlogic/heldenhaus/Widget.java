package de.nordlogic.heldenhaus;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Zeigt offene Quests und den Boss auf dem Startbildschirm. Nur zum Anschauen. */
public final class Widget extends AppWidgetProvider {
    private static final int[] ZEILEN = {R.id.w_q1, R.id.w_q2, R.id.w_q3, R.id.w_q4, R.id.w_q5};

    private static SharedPreferences daten(Context c) {
        return c.getApplicationContext().getSharedPreferences("widget", Context.MODE_PRIVATE);
    }

    /** Die App reicht jeden neuen Stand weiter, dafür braucht das Widget kein Netz. */
    static void merke(Context c, String stand) {
        if (stand == null || stand.isEmpty()) daten(c).edit().clear().commit();
        else daten(c).edit().putString("stand", stand).commit();
        zeige(c);
    }

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        zeige(c);
        Konto konto = new Konto(c);
        if (!konto.angemeldet() || !daten(c).contains("stand")) return;
        PendingResult fertig = goAsync();
        new Thread(() -> {
            try {
                hole(c, konto);
                zeige(c);
            } catch (Exception e) {
                // Ohne Netz bleibt der letzte Stand stehen
            } finally {
                if (fertig != null) fertig.finish();
            }
        }).start();
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle optionen) {
        zeige(c);
    }

    private static void hole(Context c, Konto konto) throws Exception {
        String vorher = daten(c).getString("stand", "{}");
        JSONObject offen = konto.sensor("sensor.heldenhaus_offene_quests");
        JSONObject boss = konto.sensor("sensor.heldenhaus_boss");
        JSONObject laender = konto.sensor("sensor.heldenhaus_befreite_lander");
        String neu = mische(vorher, offen, boss, laender);
        // Hat die App inzwischen selbst etwas gemeldet, ist ihr Stand der frischere
        if (vorher.equals(daten(c).getString("stand", ""))) daten(c).edit().putString("stand", neu).commit();
    }

    /** Übernimmt aus den Sensoren, was sich ohne die App geändert haben kann. */
    static String mische(String vorher, JSONObject offen, JSONObject boss, JSONObject laender) throws JSONException {
        JSONObject s = new JSONObject(vorher);
        if (offen != null && zahl(offen) >= 0) {
            JSONObject a = offen.getJSONObject("attributes");
            JSONArray quests = a.optJSONArray("quests"), liste = new JSONArray();
            for (int i = 0; quests != null && i < Math.min(6, quests.length()); i++) {
                JSONObject q = quests.getJSONObject(i);
                liste.put(new JSONObject().put("n", q.optString("name")).put("p", q.optInt("punkte")));
            }
            s.put("offen", zahl(offen)).put("liste", liste);
        }
        if (boss != null && !"unavailable".equals(boss.optString("state"))) {
            JSONObject a = boss.getJSONObject("attributes");
            boolean da = !a.isNull("lebenspunkte") && a.has("lebenspunkte");
            s.put("boss", da ? boss.optString("state") : "").put("hp", a.optInt("lebenspunkte"))
                    .put("max", a.optInt("lebenspunkte_voll"));
        }
        if (laender != null && zahl(laender) >= 0) {
            s.put("frei", zahl(laender));
            int alle = laender.getJSONObject("attributes").optInt("laender");
            if (alle > 0) s.put("alle", alle);
        }
        return s.toString();
    }

    private static int zahl(JSONObject sensor) {
        try {
            return Integer.parseInt(sensor.optString("state"));
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    static void zeige(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        if (m == null) return;
        for (int id : m.getAppWidgetIds(new ComponentName(c, Widget.class))) {
            int hoch = m.getAppWidgetOptions(id).getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 110);
            m.updateAppWidget(id, ansicht(c, daten(c).getString("stand", null), hoch));
        }
    }

    static RemoteViews ansicht(Context c, String stand, int hoch) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        v.setOnClickPendingIntent(R.id.w_alles, PendingIntent.getActivity(c, 0,
                new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT));
        JSONObject s;
        try {
            s = stand == null ? null : new JSONObject(stand);
        } catch (JSONException e) {
            s = null;
        }
        boolean da = s != null;
        v.setViewVisibility(R.id.w_leer, da ? View.GONE : View.VISIBLE);
        v.setViewVisibility(R.id.w_oben, da ? View.VISIBLE : View.GONE);
        JSONArray liste = da ? s.optJSONArray("liste") : null;
        // Eine Zeile braucht rund 24 dp, der Kopf mit Rand rund 104
        int platz = Math.max(0, Math.min(ZEILEN.length, (hoch - 104) / 24));
        for (int i = 0; i < ZEILEN.length; i++) {
            JSONObject q = liste != null && i < platz ? liste.optJSONObject(i) : null;
            v.setViewVisibility(ZEILEN[i], q == null ? View.GONE : View.VISIBLE);
            if (q != null) v.setTextViewText(ZEILEN[i], "+" + q.optInt("p") + "  " + q.optString("n"));
        }
        if (!da) return v;
        int offen = s.optInt("offen");
        boolean ruhe = s.optBoolean("ruhe");
        v.setTextViewText(R.id.w_zahl, String.valueOf(offen));
        v.setTextViewText(R.id.w_wort, offen == 1 ? "offene Quest" : "offene Quests");
        String boss = s.optString("boss");
        int max = Math.max(1, s.optInt("max")), hp = s.optInt("hp");
        v.setTextViewText(R.id.w_boss, ruhe ? "Schonzeit" : boss.isEmpty() ? offen == 0 ? "Alles geschafft!" : "Der Drache schnarcht" : boss);
        v.setViewVisibility(R.id.w_leben, boss.isEmpty() ? View.GONE : View.VISIBLE);
        v.setProgressBar(R.id.w_leben, max, hp, false);
        String frei = s.optInt("frei") + " von " + s.optInt("alle", 13) + " Ländern frei";
        v.setTextViewText(R.id.w_unten, boss.isEmpty() ? frei : hp + " von " + max + " Leben, " + frei);
        return v;
    }
}
