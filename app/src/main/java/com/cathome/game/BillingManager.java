package com.cathome.game;

import android.app.Activity;
import android.util.Base64;
import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.ConsumeParams;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.ProductDetailsResponseListener;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.PurchasesUpdatedListener;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryProductDetailsResult;
import com.android.billingclient.api.QueryPurchasesParams;
import java.security.PublicKey;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Google Play Billing wrapper. Everything here runs on the main thread (the bridge posts to it).
 * No server: a purchase is handed to the game only when Play reports PURCHASED and, for skins,
 * the acknowledgement succeeded (consumables: the consume succeeded).
 */
final class BillingManager implements PurchasesUpdatedListener {
    interface Responder {
        void respond(int requestId, String json);
        void event(String name, String json);
    }

    private interface Done<T> { void done(T value); }

    private static final class Waiter {
        final Runnable ready;
        final Done<String> failed;
        Waiter(Runnable ready, Done<String> failed) { this.ready = ready; this.failed = failed; }
    }

    private static final class Request {
        final int id;
        final String productId;
        final boolean consumable;
        Request(int id, String productId, boolean consumable) { this.id = id; this.productId = productId; this.consumable = consumable; }
    }

    private static final class Owned {
        String error;
        final List<Purchase> purchases = new ArrayList<>();
    }

    private final Activity activity;
    private final Responder responder;
    private final List<Waiter> waiters = new ArrayList<>();
    private final Map<String, ProductDetails> details = new HashMap<>();
    private final PublicKey licenseKey;
    private final boolean licenseKeyBroken;
    private BillingClient client;
    private boolean connecting;
    private Request active;

    BillingManager(Activity activity, Responder responder) {
        this.activity = activity;
        this.responder = responder;
        PublicKey key = null;
        boolean broken = false;
        String configured = BuildConfig.PLAY_LICENSE_KEY;
        if (configured != null && !configured.isEmpty()) {
            try {
                key = PurchaseRules.parsePublicKey(Base64.decode(configured, Base64.DEFAULT));
            } catch (Exception e) {
                broken = true; // misconfigured key: refuse every purchase instead of silently skipping the check
            }
        }
        this.licenseKey = key;
        this.licenseKeyBroken = broken;
    }

    // ---- lifecycle ----

    void start() {
        loadDetails(code -> { });
        acknowledgeLeftovers();
    }

    void onResume() {
        if (client != null) acknowledgeLeftovers();
    }

    void destroy() {
        if (client != null) {
            client.endConnection();
            client = null;
        }
    }

    // ---- requests from the game ----

    void purchase(int requestId, String productId, boolean consumable) {
        if (active != null) {
            responder.respond(requestId, PurchaseRules.error("BUSY"));
            return;
        }
        final Request req = new Request(requestId, productId, consumable);
        active = req;
        withClient(() -> beginPurchase(req), code -> finish(req, PurchaseRules.error(code)));
    }

    void restore(int requestId) {
        queryOwned(owned -> {
            if (owned.error != null) {
                responder.respond(requestId, PurchaseRules.error(owned.error));
                return;
            }
            List<Purchase> eligible = new ArrayList<>();
            for (Purchase p : owned.purchases) {
                String skin = PurchaseRules.firstSkin(p.getProducts());
                if (skin != null && PurchaseRules.isGrantable(skin, p.getPurchaseState()) && signatureOk(p)) eligible.add(p);
            }
            acknowledgeAll(eligible, ids -> responder.respond(requestId, PurchaseRules.restoreResult(ids)));
        });
    }

    void reconcile(int requestId) {
        queryOwned(owned -> {
            if (owned.error != null) {
                responder.respond(requestId, PurchaseRules.error(owned.error));
                return;
            }
            List<String> ids = new ArrayList<>();
            for (Purchase p : owned.purchases) {
                String skin = PurchaseRules.firstSkin(p.getProducts());
                if (skin != null && p.getPurchaseState() == PurchaseRules.STATE_PURCHASED) ids.add(skin);
            }
            responder.respond(requestId, PurchaseRules.reconcileResult(true, ids));
        });
    }

    void prices(int requestId) {
        loadDetails(code -> {
            if (code != null) {
                responder.respond(requestId, PurchaseRules.error(code));
                return;
            }
            Map<String, String> prices = new HashMap<>();
            for (Map.Entry<String, ProductDetails> e : details.entrySet()) {
                ProductDetails.OneTimePurchaseOfferDetails offer = e.getValue().getOneTimePurchaseOfferDetails();
                if (offer != null) prices.put(e.getKey(), offer.getFormattedPrice());
            }
            responder.respond(requestId, PurchaseRules.pricesResult(prices));
        });
    }

    // ---- purchase flow ----

    private void beginPurchase(Request req) {
        // A purchase of this product may already exist (paid earlier, app died before delivery): deliver it, never charge twice.
        queryOwned(owned -> {
            if (owned.error != null) {
                finish(req, PurchaseRules.error(owned.error));
                return;
            }
            for (Purchase p : owned.purchases) {
                if (!p.getProducts().contains(req.productId)) continue;
                if (p.getPurchaseState() == PurchaseRules.STATE_PENDING) {
                    finish(req, PurchaseRules.pending());
                    return;
                }
                if (p.getPurchaseState() == PurchaseRules.STATE_PURCHASED) {
                    deliver(req, p);
                    return;
                }
            }
            loadDetails(code -> {
                if (code != null) finish(req, PurchaseRules.error(code));
                else launch(req);
            });
        });
    }

    private void launch(Request req) {
        ProductDetails product = details.get(req.productId);
        if (product == null) {
            finish(req, PurchaseRules.error("ITEM_UNAVAILABLE"));
            return;
        }
        BillingFlowParams params = BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(Collections.singletonList(
                BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(product).build()))
            .build();
        BillingResult result = client.launchBillingFlow(activity, params);
        if (result.getResponseCode() != BillingClient.BillingResponseCode.OK) {
            finish(req, PurchaseRules.error(codeName(result.getResponseCode())));
        }
    }

    @Override public void onPurchasesUpdated(BillingResult result, List<Purchase> purchases) {
        final Request req = active;
        int code = result.getResponseCode();
        if (code == BillingClient.BillingResponseCode.OK && purchases != null) {
            boolean matched = false;
            for (Purchase p : purchases) {
                if (req != null && p.getProducts().contains(req.productId)) {
                    matched = true;
                    if (p.getPurchaseState() == PurchaseRules.STATE_PENDING) finish(req, PurchaseRules.pending());
                    else if (p.getPurchaseState() == PurchaseRules.STATE_PURCHASED) deliver(req, p);
                    else finish(req, PurchaseRules.error("UNSPECIFIED_STATE"));
                } else {
                    // Not the purchase being waited on (for example a pending payment that was approved later).
                    String skin = PurchaseRules.firstSkin(p.getProducts());
                    if (skin != null && p.getPurchaseState() == PurchaseRules.STATE_PURCHASED && signatureOk(p)) {
                        acknowledgeIfNeeded(p, ok -> { if (ok) responder.event("purchasesChanged", "{}"); });
                    }
                }
            }
            if (req != null && !matched) finish(req, PurchaseRules.error("NO_MATCHING_PURCHASE"));
        } else if (code == BillingClient.BillingResponseCode.USER_CANCELED) {
            if (req != null) finish(req, PurchaseRules.cancelled());
        } else if (code == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
            if (req != null) recover(req);
        } else if (req != null) {
            finish(req, PurchaseRules.error(codeName(code)));
        }
    }

    private void recover(Request req) {
        queryOwned(owned -> {
            if (owned.error != null) {
                finish(req, PurchaseRules.error(owned.error));
                return;
            }
            for (Purchase p : owned.purchases) {
                if (p.getProducts().contains(req.productId) && p.getPurchaseState() == PurchaseRules.STATE_PURCHASED) {
                    deliver(req, p);
                    return;
                }
            }
            finish(req, PurchaseRules.error("ITEM_ALREADY_OWNED"));
        });
    }

    private void deliver(Request req, Purchase p) {
        if (!signatureOk(p)) {
            finish(req, PurchaseRules.error("BAD_SIGNATURE"));
            return;
        }
        if (req.consumable) {
            final String transaction = p.getOrderId() != null ? p.getOrderId() : p.getPurchaseToken();
            consume(p, ok -> finish(req, ok ? PurchaseRules.purchasedConsumable(req.productId, transaction)
                                           : PurchaseRules.error("CONSUME_FAILED")));
        } else {
            acknowledgeIfNeeded(p, ok -> finish(req, ok ? PurchaseRules.purchased(req.productId)
                                                       : PurchaseRules.error("ACK_FAILED")));
        }
    }

    private void finish(Request req, String json) {
        if (active == req) active = null;
        responder.respond(req.id, json);
    }

    // ---- Play calls ----

    private void withClient(Runnable ready, Done<String> failed) {
        if (client == null) {
            client = BillingClient.newBuilder(activity.getApplicationContext())
                .setListener(this)
                .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
                .enableAutoServiceReconnection()
                .build();
        }
        if (client.isReady()) {
            ready.run();
            return;
        }
        waiters.add(new Waiter(ready, failed));
        if (connecting) return;
        connecting = true;
        client.startConnection(new BillingClientStateListener() {
            @Override public void onBillingSetupFinished(BillingResult result) {
                connecting = false;
                List<Waiter> list = new ArrayList<>(waiters);
                waiters.clear();
                if (result.getResponseCode() == BillingClient.BillingResponseCode.OK) {
                    for (Waiter w : list) w.ready.run();
                } else {
                    String code = codeName(result.getResponseCode());
                    for (Waiter w : list) w.failed.done(code);
                }
            }
            @Override public void onBillingServiceDisconnected() { connecting = false; }
        });
    }

    /** Calls back with null on success or an error code. */
    private void loadDetails(Done<String> done) {
        if (details.size() == PurchaseRules.allProductIds().size()) {
            done.done(null);
            return;
        }
        withClient(() -> {
            List<QueryProductDetailsParams.Product> products = new ArrayList<>();
            for (String id : PurchaseRules.allProductIds()) {
                products.add(QueryProductDetailsParams.Product.newBuilder()
                    .setProductId(id).setProductType(BillingClient.ProductType.INAPP).build());
            }
            client.queryProductDetailsAsync(
                QueryProductDetailsParams.newBuilder().setProductList(products).build(),
                new ProductDetailsResponseListener() {
                    @Override public void onProductDetailsResponse(BillingResult result, QueryProductDetailsResult found) {
                        if (result.getResponseCode() != BillingClient.BillingResponseCode.OK) {
                            done.done(codeName(result.getResponseCode()));
                            return;
                        }
                        for (ProductDetails d : found.getProductDetailsList()) details.put(d.getProductId(), d);
                        done.done(null);
                    }
                });
        }, done);
    }

    private void queryOwned(Done<Owned> done) {
        withClient(() -> client.queryPurchasesAsync(
            QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build(),
            (result, list) -> {
                Owned owned = new Owned();
                if (result.getResponseCode() == BillingClient.BillingResponseCode.OK) owned.purchases.addAll(list);
                else owned.error = codeName(result.getResponseCode());
                done.done(owned);
            }), code -> {
                Owned owned = new Owned();
                owned.error = code;
                done.done(owned);
            });
    }

    private void acknowledgeLeftovers() {
        queryOwned(owned -> {
            if (owned.error != null) return;
            List<Purchase> todo = new ArrayList<>();
            for (Purchase p : owned.purchases) {
                String skin = PurchaseRules.firstSkin(p.getProducts());
                if (skin != null && PurchaseRules.needsAcknowledge(skin, p.getPurchaseState(), p.isAcknowledged()) && signatureOk(p)) todo.add(p);
            }
            acknowledgeAll(todo, ids -> { });
        });
    }

    private void acknowledgeAll(List<Purchase> purchases, Done<List<String>> done) {
        final List<String> okIds = new ArrayList<>();
        if (purchases.isEmpty()) {
            done.done(okIds);
            return;
        }
        final int[] left = {purchases.size()};
        for (Purchase p : purchases) {
            final String skin = PurchaseRules.firstSkin(p.getProducts());
            acknowledgeIfNeeded(p, ok -> {
                if (ok) okIds.add(skin);
                if (--left[0] == 0) done.done(okIds);
            });
        }
    }

    private void acknowledgeIfNeeded(Purchase p, Done<Boolean> done) {
        if (p.isAcknowledged()) {
            done.done(Boolean.TRUE);
            return;
        }
        client.acknowledgePurchase(
            AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.getPurchaseToken()).build(),
            result -> done.done(result.getResponseCode() == BillingClient.BillingResponseCode.OK));
    }

    private void consume(Purchase p, Done<Boolean> done) {
        client.consumeAsync(
            ConsumeParams.newBuilder().setPurchaseToken(p.getPurchaseToken()).build(),
            (result, token) -> done.done(result.getResponseCode() == BillingClient.BillingResponseCode.OK));
    }

    private boolean signatureOk(Purchase p) {
        if (licenseKeyBroken) return false;
        if (licenseKey == null) return true; // no license key configured: state + acknowledgement checks only
        try {
            return PurchaseRules.verifySignature(licenseKey, p.getOriginalJson(), Base64.decode(p.getSignature(), Base64.DEFAULT));
        } catch (IllegalArgumentException e) {
            return false;
        }
    }

    private static String codeName(int code) {
        switch (code) {
            case BillingClient.BillingResponseCode.OK: return "OK";
            case BillingClient.BillingResponseCode.USER_CANCELED: return "USER_CANCELED";
            case BillingClient.BillingResponseCode.SERVICE_UNAVAILABLE: return "SERVICE_UNAVAILABLE";
            case BillingClient.BillingResponseCode.BILLING_UNAVAILABLE: return "BILLING_UNAVAILABLE";
            case BillingClient.BillingResponseCode.ITEM_UNAVAILABLE: return "ITEM_UNAVAILABLE";
            case BillingClient.BillingResponseCode.DEVELOPER_ERROR: return "DEVELOPER_ERROR";
            case BillingClient.BillingResponseCode.ERROR: return "ERROR";
            case BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED: return "ITEM_ALREADY_OWNED";
            case BillingClient.BillingResponseCode.ITEM_NOT_OWNED: return "ITEM_NOT_OWNED";
            case BillingClient.BillingResponseCode.NETWORK_ERROR: return "NETWORK_ERROR";
            case BillingClient.BillingResponseCode.SERVICE_DISCONNECTED: return "SERVICE_DISCONNECTED";
            case BillingClient.BillingResponseCode.FEATURE_NOT_SUPPORTED: return "FEATURE_NOT_SUPPORTED";
            default: return "BILLING_ERROR_" + code;
        }
    }
}
