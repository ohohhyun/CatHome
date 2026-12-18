# 결제 연결 (Google Play Billing) · v1.0

앱은 Google Play 결제로 **스킨 12종(비소모성)** 과 **유료 이어하기 1종(소모성)** 을 판매합니다. 모든 상품 가격은 KRW 1,100입니다. 게임은 무료이며 광고·계정·자체 서버가 없습니다.

## 상품 (총 13종)

| 종류 | 상품 ID | 이름 | 유형 |
|---|---|---|---|
| 의상 | cathome.hero.starlight | 별빛 마법사 | 비소모성 |
| 의상 | cathome.hero.courier | 심야 배달원 | 비소모성 |
| 의상 | cathome.hero.duck | 오리 우비 | 비소모성 |
| 의상 | cathome.hero.santa | 산타의 퇴근길 | 비소모성 |
| 고양이 | cathome.cats.royal | 왕실 냥냥단 | 비소모성 |
| 고양이 | cathome.cats.cosmic | 우주 탐사냥 | 비소모성 |
| 고양이 | cathome.cats.bakery | 갓 구운 냥이 | 비소모성 |
| 고양이 | cathome.cats.rudolph | 루돌프냥 | 비소모성 |
| 맵 | cathome.map.sakura | 벚꽃 밤산책 | 비소모성 |
| 맵 | cathome.map.neon | 네온 야시장 | 비소모성 |
| 맵 | cathome.map.snow | 첫눈 온 마을 | 비소모성 |
| 맵 | cathome.map.christmas | 크리스마스 선물 골목 | 비소모성 |
| 이어하기 | cathome.continue.once | 유료 이어하기 (한 판 1회) | 소모성 |

상품 ID 목록은 `index.html`의 `SKIN_CATALOG`와 `PurchaseRules.java`에 각각 있고, `tests/billing.test.cjs`가 둘이 같은지 검사합니다.

## 실행 모드

| 실행 환경 | 결제 모드 | 단계·모드 잠금 |
|---|---|---|
| **릴리즈 빌드** (Play 배포) | `store` 고정 (Play 결제) | 잠금 적용 (무한 모드는 10단계 후, 크레이지는 무한 50탄 후) |
| **디버그 빌드** (Actions의 `app-debug.apk`) | 기본 `preview` (결제 없이 스킨 체험) | 기본 전체 해금 |
| 브라우저로 `index.html` 직접 열기 | `preview` | 전체 해금 |

- 디버그 빌드의 **⚙ 설정** 화면 아래쪽에 *DEBUG 빌드 전용* 버튼이 나타납니다: 결제 모드 전환, 전체 해금 전환, 스킨 소유 초기화. 모드 전환은 앱을 완전히 종료한 뒤 다시 열면 적용됩니다. 릴리즈 빌드에는 이 버튼도, 자바 쪽 설정 변경도 동작하지 않습니다.
- 앱 껍데기가 모드 정보를 주지 않거나 읽을 수 없으면 게임은 **잠금 + 실제 결제 모드**로 동작합니다(열어 주는 쪽으로 실패하지 않음).
- 사이드로드한 디버그 APK에서는 Play가 결제를 허용하지 않으므로, 실제 결제 검증은 Play Console 내부 테스트 트랙에 올린 서명된 AAB로만 할 수 있습니다.

## 구조

```
index.html ── window.CatHomeStore (구매·복원·reconcile)
   └ window.CatHomeNative (자바 브리지)  ── BillingBridge ── BillingManager ── Play BillingClient
                                                └ PurchaseRules (상품 목록·판정·메시지·서명 검사)
```

- 자바 → 게임: `CatHomeNativeResult(요청번호, JSON)` / `CatHomeNativeEvent(이름, JSON)`
- 게임 → 자바(`CatHomeNative`): `getConfig`, `purchase`, `purchaseConsumable`, `restore`, `reconcile`, `prices` (+ 디버그 전용 `debugSetMode`, `debugSetUnlockAll`)
- WebView는 앱에 포함된 `file:///android_asset/` 외 모든 이동을 막아, 외부 페이지가 브리지에 접근할 수 없습니다.
- 게임에 넘기는 결과: `{status:'purchased',productId,entitlementVerified:true}` / `{status:'cancelled'}` / `{status:'pending'}` / 오류 `{error:'코드'}`. 이어하기는 `consumed:true`, `transactionId`가 추가됩니다.

## 지급 규칙

비소모성 스킨
1. Play가 `PURCHASED`로 알린 구매만 인정합니다. 보류(`PENDING`)는 지급하지 않고 나중에 승인되면 자동 복원합니다.
2. `acknowledgePurchase`가 성공한 뒤에만 게임에 `purchased`를 돌려줍니다. 앱 시작·재개 때마다 미승인 구매를 다시 승인합니다(3일 안에 승인하지 않으면 Play가 환불).
3. 이미 가진 상품을 다시 구매하려 하면 결제창 없이 기존 구매를 확인해 지급합니다(이중 청구 방지).

소모성 이어하기
1. 결제 전에 아직 소모하지 않은 구매가 있으면 결제창 없이 소모(`consumeAsync`)하고 지급합니다(결제 후 앱이 꺼진 경우의 복구).
2. 소모에 성공해야 `consumed:true`와 주문번호(`transactionId`)를 돌려줍니다. 실패하면 지급하지 않고 구매는 남겨 둡니다.
3. 한 판 1회, 크레이지 모드 금지는 게임 규칙(`paidUsed`)이 담당합니다.

복구·환불
- 앱 시작 시 한 번 `restore`(보유 스킨 확인·지급)와 `reconcile`(환불 반영)을 실행하고, **구매 복원** 버튼으로도 실행할 수 있습니다. 앱 삭제 시 저장이 지워지므로(`allowBackup=false`) 재설치 후 복원은 Play 조회로 이뤄집니다.
- `reconcile`은 Play가 **완전한 목록**을 돌려줬을 때만 소유 표시를 거둡니다. 오류·불완전·형식 오류, 또는 조회 중에 새 구매가 들어온 경우에는 아무것도 거두지 않습니다.

## 검증 수준과 한계

서버가 없습니다. 인정 근거는 ① Play 구매 상태 `PURCHASED` ② 승인/소모 성공 ③ 상품 ID 일치 ④ (선택) 영수증 서명입니다. ④는 Play Console의 라이선스 공개키를 빌드 설정 `PLAY_LICENSE_KEY`(GitHub Secret 또는 환경변수)로 넣었을 때만 검사합니다. 키 형식이 잘못되면 모든 구매를 거부합니다. 루팅·변조된 기기에서는 우회될 수 있으며, 1,100원 상품 기준으로 수용한 위험입니다. 서버 영수증 검증과 거래 원장은 구현하지 않았습니다.

## 출시 전 확인

`RELEASE_GUIDE.md`의 체크리스트를 따릅니다: 라이선스 테스터로 구매·취소·보류·앱 재시작·재설치 후 복원·이어하기 도중 강제 종료 후 재시도를 서명된 내부 테스트 빌드에서 확인합니다. 로컬 저장만으로 결제 권한을 신뢰하지 않으며, 앱 시작마다 Play 보유 내역과 맞춥니다.
