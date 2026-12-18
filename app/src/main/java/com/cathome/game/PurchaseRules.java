package com.cathome.game;

import java.security.GeneralSecurityException;
import java.security.KeyFactory;
import java.security.PublicKey;
import java.security.Signature;
import java.security.spec.X509EncodedKeySpec;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Pure decision and message rules for the Play Billing bridge. No Android types, so JVM unit tests can run it. */
final class PurchaseRules {
    private PurchaseRules() {}

    static final String CONSUMABLE_CONTINUE = "cathome.continue.once";

    /** Non-consumable skins. Must match SKIN_CATALOG in index.html (checked by tests/billing.test.cjs). */
    static final List<String> SKIN_PRODUCTS = Collections.unmodifiableList(Arrays.asList(
        "cathome.hero.starlight", "cathome.hero.courier", "cathome.hero.duck", "cathome.hero.santa",
        "cathome.cats.royal", "cathome.cats.cosmic", "cathome.cats.bakery", "cathome.cats.rudolph",
        "cathome.map.sakura", "cathome.map.neon", "cathome.map.snow", "cathome.map.christmas"));

    /** Mirrors Purchase.PurchaseState. */
    static final int STATE_PURCHASED = 1;
    static final int STATE_PENDING = 2;

    static boolean isSkin(String productId) { return productId != null && SKIN_PRODUCTS.contains(productId); }
    static boolean isConsumable(String productId) { return CONSUMABLE_CONTINUE.equals(productId); }
    static boolean isKnown(String productId) { return isSkin(productId) || isConsumable(productId); }

    static List<String> allProductIds() {
        List<String> all = new ArrayList<>(SKIN_PRODUCTS);
        all.add(CONSUMABLE_CONTINUE);
        return all;
    }

    /** First skin product id in a purchase's product list, or null. */
    static String firstSkin(List<String> products) {
        if (products == null) return null;
        for (String p : products) if (isSkin(p)) return p;
        return null;
    }

    /** True when a purchase of this product still needs acknowledgement (skins only; consumables are consumed). */
    static boolean needsAcknowledge(String productId, int state, boolean acknowledged) {
        return isSkin(productId) && state == STATE_PURCHASED && !acknowledged;
    }

    /** Whether a purchase may be handed to the game: known product, PURCHASED (not pending/unspecified). */
    static boolean isGrantable(String productId, int state) {
        return isKnown(productId) && state == STATE_PURCHASED;
    }

    // ---- result messages (JSON strings handed to the game) ----

    static String purchased(String productId) {
        return json("status", "purchased", "productId", productId, "entitlementVerified", Boolean.TRUE);
    }

    static String purchasedConsumable(String productId, String transactionId) {
        return json("status", "purchased", "productId", productId, "entitlementVerified", Boolean.TRUE,
            "consumed", Boolean.TRUE, "transactionId", transactionId);
    }

    static String cancelled() { return json("status", "cancelled"); }
    static String pending() { return json("status", "pending"); }
    static String error(String code) { return json("error", code == null ? "UNKNOWN" : code); }

    static String restoreResult(List<String> productIds) {
        JSONArray list = new JSONArray();
        for (String id : productIds) {
            list.put(new JSONObject(parse(purchased(id))));
        }
        return json("purchases", list);
    }

    static String reconcileResult(boolean complete, List<String> productIds) {
        JSONArray ids = new JSONArray();
        for (String id : productIds) ids.put(id);
        return json("complete", Boolean.valueOf(complete), "productIds", ids);
    }

    static String pricesResult(Map<String, String> prices) {
        return json("prices", new JSONObject(prices));
    }

    // ---- signature check (optional, needs the Play Console license key) ----

    static PublicKey parsePublicKey(byte[] x509) throws GeneralSecurityException {
        return KeyFactory.getInstance("RSA").generatePublic(new X509EncodedKeySpec(x509));
    }

    static boolean verifySignature(PublicKey key, String signedData, byte[] signature) {
        if (key == null || signedData == null || signature == null) return false;
        try {
            Signature s = Signature.getInstance("SHA1withRSA");
            s.initVerify(key);
            s.update(signedData.getBytes("UTF-8"));
            return s.verify(signature);
        } catch (Exception e) {
            return false;
        }
    }

    // ---- helpers ----

    private static java.util.Map<String, Object> parse(String json) {
        try {
            JSONObject o = new JSONObject(json);
            java.util.Map<String, Object> m = new java.util.HashMap<>();
            java.util.Iterator<String> it = o.keys();
            while (it.hasNext()) { String k = it.next(); m.put(k, o.get(k)); }
            return m;
        } catch (JSONException e) {
            throw new IllegalStateException(e);
        }
    }

    private static String json(Object... keysAndValues) {
        JSONObject o = new JSONObject();
        try {
            for (int i = 0; i + 1 < keysAndValues.length; i += 2) o.put((String) keysAndValues[i], keysAndValues[i + 1]);
        } catch (JSONException e) {
            throw new IllegalStateException(e);
        }
        return o.toString();
    }
}
