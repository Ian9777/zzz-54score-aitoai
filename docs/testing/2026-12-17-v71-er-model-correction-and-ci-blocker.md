# v71 ER 模型第三輪核對與 Windows 依賴鎖定 CI 阻擋（2026-12-17）

## 範圍與保護

- 唯一候選產品主程式：`shared/app/ZZZ54Score_v70_Source.html`
- 候選 Blob SHA：`a0749c9caadf4e1acdcff00ea109d5c0ca36933e`
- PR #8 最新讀取 head：`43a19eddda002c9af56676b39a98e3bacd2437ad`（Draft／Open／未合併）
- 本紀錄只新增稽核文件；未修改產品 HTML、公式、玩家資料、main、v70 FIX8 或 Google Sites。

## 一、候選程式實際內容

`makeAttackAgent(cfg)` 對所有有 `erReq` 的角色共用以下模型：

```js
const erBonus = cfg.erReq
  ? Math.min(700, Math.max(0, ((s.er || 0) - 1.56) / (3.68 - 1.56) * 700))
  : 0;
const atkIn = Math.max(0, s.atk) + 1000 + erBonus;
```

共用提示文字亦固定宣稱 ER 3.68 是「+700 攻擊轉化」上限。ATTACK_CONFIGS 中奧菲絲與希希芙的 `erReq` 都是 3.74。

這不只是目標門檻精度問題：兩人的技能效果類型不同，而且候選模型把 ER 的全部增益都加到單角攻擊力，再乘入單角暴擊公式。

## 二、希希芙（Cissia）— F-112 的正式版本核對

Pity.gg 的 3.2.0 release 技能資料及 Core F 表列出：

- Core F 基礎電傷 DEF ignore：6%。
- 初始 Energy Regen 高於 1.4 後，每增加 0.12，額外無視 1% DEF。
- 上限：25%；對應滿額 ER：1.4 + 19 × 0.12 = 3.68。
- Core F 的 Corrode Bone 傷害倍率：335% ATK。
- Release 3.2.0 技能文字描述全隊 Electric DMG 的 DEF ignore；較早 beta 2.7.1 曾列 Electric 與對 Venom Mark 敵人的 Physical DMG，不能把 beta 範圍直接套用到 release 版本。

來源：
- Pity.gg Cissia 技能與 Core stage：https://pity.gg/zenless-zone-zero/characters/cissia
- Gachabase Cissia release 3.2.0：https://zzz.gachabase.net/agents/1521/cissia/release/3.2.0/18761130
- 早期 beta 2.7.1（僅供版本差異對照）：https://zzz.gachabase.net/agents/1521/1521/beta/2.7.1/13902116?lang=en

### 已確認差異

1. 候選模型在 ER=1.56 時把 ER 增益設為 0；但 Core F 本身已具有 6% 基礎 DEF ignore。
2. ER 的額外收益被錯誤轉為 ATK；正確機制是對適用的 Electric DMG 提高敵方 DEF ignore。
3. 候選公式沒有 Venom／Corrode Bone 的傷害與有效期間，也沒有表達隊伍 Electric DMG 的適用範圍。
4. `erReq=3.74` 高於技能滿額門檻 3.68；3.74 可是配裝目標，但不能當成技能硬門檻。

### 回歸測試向量（先驗證遊戲門檻，再落實公式）

- Core F，ER 1.40：6%。
- ER 1.52：跨過第一個 +0.12 門檻，核對是否為 7%。
- ER 1.56：必須不是 0%；核對階梯取整。
- ER 1.64：核對第二個增幅門檻。
- ER 3.68：25%。
- ER >3.68：維持 25%。
- Venom 存在、Venom 耗盡後 30 秒、效果結束後，分別核對 DEF ignore 有效期。
- 僅對 release 版本定義的適用 Electric DMG 套用；不得把 DEF ignore 直接乘在所有傷害類型或整個單角總分上。

**修正前置條件：** 先確定 ZZZ 54 Score 對希希芙的目標是「本人輸出」還是「本人＋隊伍貢獻」。若只評本人，需界定 Corrode Bone 與隊友傷害的納入方式；若評隊伍收益，需增加隊伍傷害組成／覆蓋率口徑。不得把全隊收益任意灌進單角分數。

## 三、奧菲絲&「鬼火」（Orphie & Magus）— F-113／F-114 校正

現行 3.4 配裝資料（Pity.gg，2026-12-03 檢查）描述 Zeroed In 提供 280–700 ATK。技能數值表顯示不同 Core Skill stage 的基礎與上限不同：Core Base 為 +130／上限 +340；Core F 為 +280／上限 +700。

Core F 技能規則：
- Zeroed In 啟動後，全隊先獲得 +280 ATK。
- 初始 ER ≥1.6 後，每增加 0.1 ER，額外 +20 ATK。
- 基礎與額外 ATK 合計最高 +700。
- 依每 0.1 一階的文字推算，從 1.6 到 3.7 有 21 個增幅階梯，達 +700；實際小數門檻與遊戲面板顯示仍需驗證。

來源：
- Pity.gg Orphie guide（標示已核對 Version 3.4）：https://pity.gg/zenless-zone-zero/characters/orphie-magnusson-magus/guide
- Pity.gg Orphie skills：https://pity.gg/zenless-zone-zero/characters/orphie-magnusson-magus
- GachaFans Core stage 數值表：https://gachafans.com/zzz/characters/orphie-magnusson-magus
- Prydwen 頁面目前呈現 +130／上限 +340，與 Core Base stage 相符；不可將其直接當作 Core F 的上限：https://www.prydwen.gg/zenless/characters/orphie-and-magus

### 已確認差異與修正

1. 候選模型在 ER=1.56 時給 0 額外 ATK，漏掉 Zeroed In 的 Core F 基礎 +280。
2. 候選模型把 +700 當成額外增量；正確應為「基礎 +280 與額外增益合計最多 +700」，不可再把 +280 加在 +700 之外。
3. ER 起算點應依技能文字 1.6，不是共用公式的 1.56。
4. 3.68 是共用公式的錯誤封頂點；按 Core F 每 0.1 +20 的規則，理論滿額點為 3.7。3.74 是配裝頁可能採用的目標值，不應混同為技能門檻。
5. Zeroed In 是全隊 Buff，且要先由 Heat Charge 命中啟動、持續 12 秒並可由 Aftershock 延長；單角模型若採固定 100% uptime，必須明示這是假設。

### 回歸測試向量

- Core Base：基礎 +130、總上限 +340；Core F：基礎 +280、總上限 +700。
- Core F ER 1.50／1.59：Buff 啟動時仍應核對基礎 +280。
- ER 1.60：+280。
- ER 1.69：核對是否仍 +280。
- ER 1.70：核對是否 +300。
- ER 3.68／3.69／3.70／3.74：確認最後幾階的離散門檻與封頂。
- Heat Charge 未命中、命中後 12 秒、Aftershock 延長及延長上限，分開核對 Buff uptime。

## 四、Windows 依賴鎖定 CI：根因已定位

PR #8 head `43a19eddda002c9af56676b39a98e3bacd2437ad` 的 workflow run `49623279532`：

- CPython 3.14 x64 Preflight：success。
- CPython 3.15.3 x64 Preflight：success。
- 兩個 Hashed dependency lock jobs：failure。
- 兩者均在 `pip-compile` 失敗，錯誤為：
  `ImportError: cannot import name 'stdlib_pkgs' from 'pip._internal.utils.compat'`
- Workflow 固定安裝 `pip-tools==7.5.2`，此前又執行 pip upgrade。

上游資料顯示這是 pip 26.2 移除 pip-tools 所依賴的 pip 私有 API 所造成的相容性問題；pip-tools 7.6.1 加入 pip 26.2 相容性，7.7.0（2026-11-15）新增 Python 3.15 支援，並要求 pip >=26.2.2。

來源：
- pip-tools issue #2436：https://github.com/pypa/pip-tools/issues/2436
- pip-tools 7.7.0 changelog：https://pip-tools.pypa.io/en/stable/changelog/

### 建議修正（尚未寫入 PR #8）

- 將 workflow 的 pip-tools pin 從 7.5.2 更新至 7.7.0。
- 保留 Python 3.14 與 3.15.3 matrix。
- 重新執行兩版本 lock generation、`pip install --dry-run --require-hashes` 與產物上傳。
- 只有兩個版本均成功產生並驗證 lock，才可標示依賴鎖定 CI 通過。
- 不把 Preflight success 誤稱為 EXE build 或 Windows GUI 驗收。

## 五、本輪判定

- F-112：希希芙 ER→ATK 錯置及 Core F 基礎 DEF ignore 漏算，確認。
- F-113：奧菲絲 3.68 封頂與 3.74 目標值混淆；3.7 是依 Core F 每 0.1 增加 +20 的技能門檻推算，仍待遊戲面板精度驗證。
- F-114：奧菲絲 Core F 基礎 +280 漏算，確認；需與 +700 總上限合併理解。
- F-115：依賴鎖定 CI 固定 pip-tools 7.5.2 與升級後 pip 不相容；根因與可行升級版本已找到，尚未修改 workflow／重跑。
- 本輪未修改產品 HTML、評分公式、main、v70 FIX8 或 Google Sites。
