package com.cathome.game;

import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.WebViewClient;
import android.window.OnBackInvokedCallback;
import android.window.OnBackInvokedDispatcher;

public class MainActivity extends Activity {
    private WebView game;
    private BillingBridge bridge;
    @Override public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        game = new WebView(this);
        game.setBackgroundColor(0xff161c32);
        WebSettings settings = game.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        game.setWebViewClient(new WebViewClient() {
            // The game is fully bundled: never navigate anywhere else, so the bridge below cannot be reached by outside pages.
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return !request.getUrl().toString().startsWith("file:///android_asset/");
            }
        });
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        bridge = new BillingBridge(this, game);
        game.addJavascriptInterface(bridge, "CatHomeNative");
        setContentView(game);
        game.loadUrl("file:///android_asset/index.html");
        bridge.start();
        // targetSdk 36: Android 13+ no longer calls onBackPressed(), so register a back callback instead.
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                new OnBackInvokedCallback() { @Override public void onBackInvoked() { handleBack(); } });
        }
    }
    private void handleBack() {
        if (game == null) return;
        game.evaluateJavascript("if(closeTopPanel()){}else if(state==='play'){panel('pause')}else if(state==='pause'){resume()}else{goHome()}", null);
    }
    @Override protected void onPause() {
        game.evaluateJavascript("if(state==='play')panel('pause');pauseMusic();flushSave();", null);
        game.onPause();
        super.onPause();
    }
    @Override protected void onResume() { super.onResume(); if(game != null) game.onResume(); if(bridge != null) bridge.onResume(); }
    @Override public void onBackPressed() { handleBack(); }
    @Override protected void onDestroy() { if(bridge != null) bridge.destroy(); game.destroy(); super.onDestroy(); }
}
