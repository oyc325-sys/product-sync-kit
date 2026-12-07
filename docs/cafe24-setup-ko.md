# Cafe24 연동 설정 가이드 (한국어)

product-sync-kit으로 상품을 실제 Cafe24 쇼핑몰에 등록하려면 Cafe24 Admin API 액세스 토큰이 필요합니다.

## 1. 개발자센터에서 앱 만들기

Cafe24 개발자센터(https://developers.cafe24.com)에 가입한 뒤 새 앱을 만듭니다. 권한(Scope)에는 상품 쓰기 권한(mall.write_product)을 포함하세요.

## 2. 액세스 토큰 발급

Cafe24는 OAuth 2.0 방식을 사용합니다. 쇼핑몰 운영자 계정으로 앱 설치를 승인하면 인증 코드가 발급되고, 이 코드를 토큰 요청 주소(https://{mall_id}.cafe24api.com/api/v2/oauth/token)로 보내 액세스 토큰을 받습니다. 자세한 절차는 개발자센터의 인증 문서를 따르세요.

## 3. 환경 변수 설정

저장소의 .env.example을 참고해 CAFE24_MALL_ID와 CAFE24_ACCESS_TOKEN을 설정합니다. 토큰은 절대 저장소에 커밋하지 마세요.

## 4. 먼저 미리보기로 확인

product-sync examples/sample_products.csv --dry-run

출력된 내용이 맞는지 확인한 뒤 --dry-run을 빼고 실행하면 상품이 등록됩니다. 기본값은 진열 안 함, 판매 안 함 상태이므로 관리자 화면에서 확인한 뒤 공개하세요.

## 참고

액세스 토큰은 유효 시간이 짧으므로 만료되면 리프레시 토큰으로 다시 발급받아야 합니다. 자동 갱신 기능은 로드맵에 있습니다.
