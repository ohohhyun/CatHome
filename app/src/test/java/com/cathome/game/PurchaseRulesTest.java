package com.cathome.game;

import static org.junit.Assert.*;

import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;

public class PurchaseRulesTest {
    @Test public void catalogHasTwelveSkinsAndOneConsumable() {
        assertEquals(12, PurchaseRules.SKIN_PRODUCTS.size());
        assertEquals(12, new HashSet<>(PurchaseRules.SKIN_PRODUCTS).size());
        assertEquals(13, PurchaseRules.allProductIds().size());
        assertTrue(PurchaseRules.isConsumable("cathome.continue.once"));
        assertFalse(PurchaseRules.isSkin("cathome.continue.once"));
        assertFalse(PurchaseRules.isKnown("cathome.hero.unknown"));
        assertFalse(PurchaseRules.isKnown(null));
    }

    @Test public void onlyPurchasedKnownProductsAreGrantable() {
        assertTrue(PurchaseRules.isGrantable("cathome.map.neon", PurchaseRules.STATE_PURCHASED));
        assertFalse(PurchaseRules.isGrantable("cathome.map.neon", PurchaseRules.STATE_PENDING));
        assertFalse(PurchaseRules.isGrantable("cathome.map.neon", 0));
        assertFalse(PurchaseRules.isGrantable("com.other.item", PurchaseRules.STATE_PURCHASED));
    }

    @Test public void acknowledgeOnlyForUnacknowledgedPurchasedSkins() {
        assertTrue(PurchaseRules.needsAcknowledge("cathome.hero.duck", PurchaseRules.STATE_PURCHASED, false));
        assertFalse(PurchaseRules.needsAcknowledge("cathome.hero.duck", PurchaseRules.STATE_PURCHASED, true));
        assertFalse(PurchaseRules.needsAcknowledge("cathome.hero.duck", PurchaseRules.STATE_PENDING, false));
        assertFalse("consumables are consumed, never acknowledged here",
            PurchaseRules.needsAcknowledge("cathome.continue.once", PurchaseRules.STATE_PURCHASED, false));
    }

    @Test public void firstSkinPicksTheSkinFromAProductList() {
        assertEquals("cathome.cats.royal", PurchaseRules.firstSkin(Arrays.asList("x.y.z", "cathome.cats.royal")));
        assertNull(PurchaseRules.firstSkin(Collections.singletonList("cathome.continue.once")));
        assertNull(PurchaseRules.firstSkin(null));
    }

    @Test public void resultMessagesMatchTheGameContract() throws Exception {
        JSONObject ok = new JSONObject(PurchaseRules.purchased("cathome.hero.duck"));
        assertEquals("purchased", ok.getString("status"));
        assertEquals("cathome.hero.duck", ok.getString("productId"));
        assertTrue(ok.getBoolean("entitlementVerified"));

        JSONObject c = new JSONObject(PurchaseRules.purchasedConsumable("cathome.continue.once", "GPA.1"));
        assertTrue(c.getBoolean("consumed"));
        assertEquals("GPA.1", c.getString("transactionId"));
        assertTrue(c.getBoolean("entitlementVerified"));

        assertEquals("cancelled", new JSONObject(PurchaseRules.cancelled()).getString("status"));
        assertEquals("pending", new JSONObject(PurchaseRules.pending()).getString("status"));
        assertEquals("BILLING_UNAVAILABLE", new JSONObject(PurchaseRules.error("BILLING_UNAVAILABLE")).getString("error"));
        assertEquals("UNKNOWN", new JSONObject(PurchaseRules.error(null)).getString("error"));
    }

    @Test public void restoreAndReconcileMessages() throws Exception {
        JSONArray list = new JSONObject(PurchaseRules.restoreResult(Arrays.asList("cathome.map.neon", "cathome.cats.royal"))).getJSONArray("purchases");
        assertEquals(2, list.length());
        assertEquals("cathome.map.neon", list.getJSONObject(0).getString("productId"));
        assertEquals("purchased", list.getJSONObject(0).getString("status"));
        assertTrue(list.getJSONObject(1).getBoolean("entitlementVerified"));

        JSONObject rec = new JSONObject(PurchaseRules.reconcileResult(true, Collections.singletonList("cathome.map.neon")));
        assertTrue(rec.getBoolean("complete"));
        assertEquals(1, rec.getJSONArray("productIds").length());
        assertFalse(new JSONObject(PurchaseRules.reconcileResult(false, Collections.<String>emptyList())).getBoolean("complete"));
    }

    @Test public void pricesMessage() throws Exception {
        Map<String, String> prices = new HashMap<>();
        prices.put("cathome.hero.duck", "\u20a91,100");
        assertEquals("\u20a91,100", new JSONObject(PurchaseRules.pricesResult(prices)).getJSONObject("prices").getString("cathome.hero.duck"));
    }

    @Test public void signatureVerification() throws Exception {
        KeyPairGenerator gen = KeyPairGenerator.getInstance("RSA");
        gen.initialize(2048);
        KeyPair pair = gen.generateKeyPair();
        String data = "{\"productId\":\"cathome.hero.duck\"}";
        Signature signer = Signature.getInstance("SHA1withRSA");
        signer.initSign(pair.getPrivate());
        signer.update(data.getBytes("UTF-8"));
        byte[] sig = signer.sign();

        java.security.PublicKey key = PurchaseRules.parsePublicKey(pair.getPublic().getEncoded());
        assertTrue(PurchaseRules.verifySignature(key, data, sig));
        assertFalse("tampered data", PurchaseRules.verifySignature(key, data + " ", sig));
        byte[] bad = sig.clone();
        bad[0] ^= 1;
        assertFalse("tampered signature", PurchaseRules.verifySignature(key, data, bad));
        assertFalse("no key", PurchaseRules.verifySignature(null, data, sig));
        assertFalse("no signature", PurchaseRules.verifySignature(key, data, null));
    }
}
