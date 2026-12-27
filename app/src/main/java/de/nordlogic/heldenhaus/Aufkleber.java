package de.nordlogic.heldenhaus;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.nfc.NdefMessage;
import android.nfc.NdefRecord;
import android.nfc.NfcAdapter;
import android.nfc.Tag;
import android.nfc.tech.Ndef;
import android.nfc.tech.NdefFormatable;
import android.os.Handler;
import android.os.Looper;

import org.json.JSONObject;

import java.io.IOException;
import java.util.function.Consumer;

/** Liest und beschreibt NFC-Aufkleber. Auf dem Aufkleber steht nur eine Zufallszahl. */
final class Aufkleber {
    private static final String ANFANG = "heldenhaus://q/";
    private final Activity fenster;
    private final NfcAdapter nfc;
    private final Consumer<String> js;

    Aufkleber(Activity fenster, Consumer<String> js) {
        this.fenster = fenster;
        this.js = js;
        nfc = NfcAdapter.getDefaultAdapter(fenster);
    }

    String zustand() {
        return nfc == null ? "nein" : nfc.isEnabled() ? "ja" : "aus";
    }

    /** Die Zufallszahl eines gescannten Aufklebers oder null. */
    static String aus(Intent i) {
        if (i == null || !NfcAdapter.ACTION_NDEF_DISCOVERED.equals(i.getAction())
                || (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0 || i.getData() == null) {
            return null;
        }
        String s = i.getData().toString();
        String zahl = s.startsWith(ANFANG) ? s.substring(ANFANG.length()) : "";
        return zahl.matches("[0-9a-f]{32}") ? zahl : null;
    }

    void schreibe(String zahl) {
        if (nfc == null || zahl == null || !zahl.matches("[0-9a-f]{32}")) return;
        NdefMessage text = new NdefMessage(NdefRecord.createUri(Uri.parse(ANFANG + zahl)),
                NdefRecord.createApplicationRecord(fenster.getPackageName()));
        nfc.enableReaderMode(fenster, t -> beschreibe(t, text), NfcAdapter.FLAG_READER_NFC_A
                | NfcAdapter.FLAG_READER_NFC_B | NfcAdapter.FLAG_READER_NFC_F | NfcAdapter.FLAG_READER_NFC_V, null);
    }

    void stopp() {
        if (nfc != null && !fenster.isDestroyed()) nfc.disableReaderMode(fenster);
    }

    private void beschreibe(Tag t, NdefMessage text) {
        try {
            Ndef da = Ndef.get(t);
            if (da != null) {
                try (Ndef n = da) {
                    n.connect();
                    if (!n.isWritable()) throw new IOException("Dieser Aufkleber ist schreibgeschützt. Nimm bitte einen anderen.");
                    if (n.getMaxSize() < text.toByteArray().length) throw new IOException("Dieser Aufkleber hat zu wenig Platz. Nimm bitte einen anderen.");
                    n.writeNdefMessage(text);
                }
            } else {
                NdefFormatable leer = NdefFormatable.get(t);
                if (leer == null) throw new IOException("Diesen Aufkleber kann ich nicht beschreiben. Nimm bitte einen anderen.");
                try (NdefFormatable n = leer) {
                    n.connect();
                    n.format(text);
                }
            }
            // Erst wieder zuhören, wenn der Aufkleber weg ist. Sonst wäre die Quest gleich erledigt.
            nfc.ignore(t, 1000, () -> fenster.runOnUiThread(this::stopp), new Handler(Looper.getMainLooper()));
            js.accept("window.geschrieben(true)");
        } catch (Exception e) {
            String m = e.getMessage() != null && e.getMessage().startsWith("Dies") ? e.getMessage()
                    : "Das hat nicht geklappt. Halt den Aufkleber noch einmal ruhig ans Handy.";
            js.accept("window.geschrieben(false," + JSONObject.quote(m) + ")");
        }
    }
}
