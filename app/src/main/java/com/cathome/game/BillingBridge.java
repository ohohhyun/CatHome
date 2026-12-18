package com.cathome.game;

import android.app.Activity;
import android.content.SharedPreferences;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import org.json.JSONObject;

/**
 * The only object the game page can call (exposed as window.CatHomeNative). The page is bundled in the app and
 * every navigation away from it is blocked, so no outside page can reach this.
 * Release builds always report 'store' and locked progression; the debug setters do nothing there.
 */
final class BillingBridge implements BillingManager.Responder {
    private final Activity activity;
    private final WebView web;
    private final SharedPreferences prefs;
    private final BillingManager billing;

    BillingBridge(Activity activity, WebView web) {
        this.activity = activity;
        this.web = web;
        this.prefs = activity.getSharedPreferences("cathome_debug", Activity.MODE_PRIVATE);
        this.billing = new BillingManager(activity, this);
    }

    private String checkoutMode() { return BuildConfig.DEBUG ? prefs.getString("mode", "preview") : "store"; }
    private boolean unlockAll() { return BuildConfig.DEBUG && prefs.getBoolean("unlockAll", true); }

    void start() { if ("store".equals(checkoutMode())) billing.start(); }
    void onResume() { if ("store".equals(checkoutMode())) billing.onResume(); }
    void destroy() { billing.destroy(); }

    @JavascriptInterface public String getConfig() {
        try {
            return new JSONObject().put("debug", BuildConfig.DEBUG).put("checkoutMode", checkoutMode())
                .put("unlockAll", unlockAll()).put("version", BuildConfig.VERSION_NAME).toString();
        } catch (Exception e) {
            return "{\"debug\":false,\"checkoutMode\":\"store\",\"unlockAll\":false}";
        }
    }

    @JavascriptInterface public void purchase(final int requestId, final String productId) {
        ui(() -> {
            if (!PurchaseRules.isSkin(productId)) respond(requestId, PurchaseRules.error("UNKNOWN_PRODUCT"));
            else billing.purchase(requestId, productId, false);
        });
    }

    @JavascriptInterface public void purchaseConsumable(final int requestId, final String productId) {
        ui(() -> {
            if (!PurchaseRules.isConsumable(productId)) respond(requestId, PurchaseRules.error("UNKNOWN_PRODUCT"));
            else billing.purchase(requestId, productId, true);
        });
    }

    @JavascriptInterface public void restore(final int requestId) { ui(() -> billing.restore(requestId)); }
    @JavascriptInterface public void reconcile(final int requestId) { ui(() -> billing.reconcile(requestId)); }
    @JavascriptInterface public void prices(final int requestId) { ui(() -> billing.prices(requestId)); }

    @JavascriptInterface public void debugSetMode(String mode) {
        if (!BuildConfig.DEBUG) return;
        if ("store".equals(mode) || "preview".equals(mode)) prefs.edit().putString("mode", mode).apply();
    }

    @JavascriptInterface public void debugSetUnlockAll(boolean value) {
        if (!BuildConfig.DEBUG) return;
        prefs.edit().putBoolean("unlockAll", value).apply();
    }

    @Override public void respond(int requestId, String json) {
        script("window.CatHomeNativeResult(" + requestId + "," + JSONObject.quote(json) + ")");
    }

    @Override public void event(String name, String json) {
        script("window.CatHomeNativeEvent(" + JSONObject.quote(name) + "," + JSONObject.quote(json) + ")");
    }

    private void script(final String code) {
        ui(() -> web.evaluateJavascript("if(window.CatHomeNativeResult){" + code + "}", null));
    }

    private void ui(Runnable r) { activity.runOnUiThread(r); }
}
