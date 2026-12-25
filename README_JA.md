# MarketFlow 店舗運営管理システム

[中文 README](README.md)

日本のスーパーマーケット業務を想定したマルチ店舗対応の運営管理デモシステムです。  
**FastAPI + MySQL 8.4 + Redis + Vue 3 + TypeScript + ECharts** で構築し、仕入・ロット在庫・期限管理・値引きルール・模擬レジ会計・経営分析・AI 補助クエリまで一貫して実装しています。

> 本プロジェクトは学習・ポートフォリオ展示用のデモシステムであり、データはすべてシミュレーションデータ（`scripts/seed_japanese_demo.py` で生成した日本スーパー向けサンプル）です。

## 主な機能

| モジュール | 概要 |
| --- | --- |
| 店舗・本部管理 | 従業員と選択店舗による閲覧スコープ制御（他店舗は読み取り専用）、本部からの店舗・部門・権限管理 |
| 商品・仕入先 | 部門/カテゴリ分類、仕入先カタログ、価格・見切り/低在庫アラート閾値管理 |
| 発注計画 | 過去売上に基づく7日間自動推奨、手動上書き、最低在庫設定、締切ロック |
| 自動仕入・検品 | 日本時間 12:00 締切ロックと発注書生成、入荷検品によるロット作成 |
| ロット在庫・廃棄 | ロット別残数・賞味期限・期限間近/期限切れステータス、手動廃棄と在庫変動履歴 |
| 値引き・模擬会計 | 割引率/定額/固定価格ルール（単発・毎日・毎週）、最適価格プレビュー、冪等リクエストIDによる二重減算防止 |
| 経営分析 | ECharts による売上・原価・粗利・粗利率・廃棄損失・部門比較・時系列トレンド表示（日/英/中 多言語UI対応） |
| 連絡事項・監査 | 全体/部門/個人向け連絡事項と既読確認、変更前後スナップショット付き操作監査ログ |
| AI アシスタント | 業務データの問い合わせと承認カード付き操作提案（従業員ごとに暗号化 API Key を保持、未設定時は主要業務機能が独立して動作） |

## 設計・エンジニアリングの工夫

- **レイヤード構造**: `app/routers/` → `app/services/` → `app/crud/` → `app/models/` に責務を分離し、権限検証を Service 層で徹底。
- **トランザクションと冪等性**: 販売会計・廃棄・在庫調整・検品に行ロックとトランザクションを適用し、`expected_version` 楽観ロック（409 競合検知）とリクエストIDで二重処理を防止。
- **タイムゾーン統一とキャッシュ**: 業務日付を `Asia/Tokyo` に統一。履歴レポート（3分）と売上予測（24時間）を Redis（未設定時はメモリキャッシュ）へ退避し、リアルタイム在庫や権限チェックはキャッシュ対象外に設計。
- **品質ゲート & CI**: GitHub Actions で `ruff check` / `ruff format` / `mypy` / `pytest` / MySQL 競合検証 / `vitest` / `vue-tsc` / Docker Compose 起動確認を自動化。

## クイックスタート

### 1. Docker Compose（推奨）

```bash
cp .env.deploy.example .env
# .env 内のプレースホルダ（APP_SECRET_KEY / DB パスワード等）を置き換えてください
docker compose build
docker compose up -d mysql redis
docker compose run --rm backend python -m alembic upgrade head
docker compose up -d backend scheduler frontend
```

起動後、`http://localhost:8080/` で画面、`http://localhost:8080/health/ready` で DB/Redis 疎通を確認できます。

### 2. ローカル開発（サンプルデータ付き）

```bash
python3 scripts/setup.py
# .env の APP_DATABASE_URL / APP_INITIAL_MANAGER_PASSWORD を設定
source .venv/bin/activate
python -m alembic upgrade head
python -m scripts.bootstrap_manager
python scripts/seed_japanese_demo.py   # 日本スーパー向け 2 か月分のデモデータ投入
python -m uvicorn app.main:app --reload
```

別ターミナルでフロントエンドを起動します：

```bash
cd frontend
npm ci
npm run dev
```

## テストと品質チェック

```bash
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m mypy app
python -m pytest
cd frontend && npm test && npm run build
```

## AI活用のポイント

- **要件分解と設計主導**: スーパー現場の業務課題（ロット期限・見切り・廃棄・発注締切）を人間側で要件定義し、`COMMANDS.md` / `NAMING.md` に命名規則とコマンドを明文化して AI に段階実装を依頼。
- **責務分離のリファクタリング**: 肥大化したエンドポイントを AI と協働して `routers / services / crud` に段階分割し、そのたびに `pytest` と `vitest` で回帰確認を実施。
- **AI 出力の検証と人間による最終判断**:
  - `mypy` の型エラー（`app/core/cache.py`）や、UTC 環境と `Asia/Tokyo` の時差で落ちた割引ルールテスト（`tests/test_discount_rules.py`）を自動テストで検知して修正。
  - クリーンな MySQL 8.4 上で初回セットアップを実行し、`scripts/bootstrap_manager.py` が多店舗制約 `ck_employee_store_matches_role` に抵触する不具合を実測で発見・修正。
  - `.env`・API Key・一時ファイル（`.tmp-share/` 等）がリポジトリに混入しないよう定期監査を実施。
