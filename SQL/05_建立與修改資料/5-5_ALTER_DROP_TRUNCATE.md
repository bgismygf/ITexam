# 5-5 ALTER、DROP、TRUNCATE 🎯

## 🔰 初學者版：先看這裡

> 第一次讀這課，先讀完這一段，看懂了再往下讀完整版。
> 整段都用同一個比喻：**一本筆記本**。

### 1. 三種「刪除」，差在刪掉多少

| 指令 | 筆記本比喻 | 刪掉什麼 | 筆記本還在嗎 |
|---|---|---|---|
| `DELETE` | 用**橡皮擦**一行一行擦 | 資料（可以只擦幾行） | ✅ 在 |
| `TRUNCATE` | 把內頁**全部撕掉**，封面留著 | 全部資料 | ✅ 在（空的） |
| `DROP` | 整本**丟進垃圾桶** | 資料＋結構 | ❌ 不在了 |

### 2. 選哪一個？

- 只想刪**某幾筆** → `DELETE ... WHERE ...`
- 想**全部清空**，但表還要用 → `TRUNCATE`（比 DELETE 快）
- 這張表**整個不要了** → `DROP`

### 3. 為什麼 DELETE 比較慢？

橡皮擦一行一行擦，每擦一行都要**記下來**（寫進 log），所以擦錯了可以復原，但比較慢。
TRUNCATE 是整疊撕掉，不一行一行記，所以很快。

### 4. ALTER：改筆記本的格式

`ALTER TABLE` 不是刪除，而是**改結構**，例如在每頁多畫一欄「備註」（新增欄位）。

### 初學者的閱讀順序

| 順序 | 讀哪一節 | 說明 |
|---|---|---|
| 1 | DELETE vs TRUNCATE vs DROP | **必考**，先看「記法」，再看表格的前四列 |
| 2 | DROP、TRUNCATE | 看語法 |
| 3 | ALTER TABLE | 先記「新增欄位」的寫法就好 |
| 4 | 比較表的後四列（速度、ROLLBACK、Trigger、自動編號） | **第一次可以先跳過**，讀完第 7、9 單元再回來看 |

### 初學者小測驗

1. 只想刪除「已畢業」的學生資料，應該用？
   (A) DELETE (B) TRUNCATE (C) DROP
2. 執行哪一個指令後，表本身就不存在了？
   (A) TRUNCATE (B) DROP
3. 要在表中新增一個欄位，應該用？
   (A) ALTER TABLE (B) UPDATE

<details>
<summary>看答案</summary>

1. **(A)** 只有 DELETE 可以加 WHERE 只刪部分資料
2. **(B)** DROP 連結構一起刪掉
3. **(A)** 改結構用 ALTER
</details>

---

以下是**完整版**（考試程度）。

## ALTER TABLE：修改表結構

| 動作 | 語法 | SQLite |
|---|---|---|
| 新增欄位 | `ALTER TABLE t ADD COLUMN 欄位 型態;` | ✅ |
| 欄位改名 | `ALTER TABLE t RENAME COLUMN 舊名 TO 新名;` | ✅（3.25+） |
| 刪除欄位 | `ALTER TABLE t DROP COLUMN 欄位;` | ✅（3.35+） |
| 表改名 | `ALTER TABLE t RENAME TO 新表名;` | ✅ |
| 修改欄位型態 | `ALTER TABLE t ALTER COLUMN 欄位 新型態;`（SQL Server）<br>`ALTER TABLE t MODIFY 欄位 新型態;`（MySQL、Oracle） | ❌ 不支援 |
| 新增 / 刪除限制條件 | `ALTER TABLE t ADD CONSTRAINT ...;` | ❌ 不支援 |

新增欄位後，**原本的資料**在新欄位填什麼？用 exams 的練習表 `my_ex`（exam_id、year、subject 三欄）實際試：

```sql
ALTER TABLE my_ex ADD COLUMN note TEXT;
ALTER TABLE my_ex ADD COLUMN done INTEGER DEFAULT 0;
SELECT * FROM my_ex;
```

| exam_id | year | subject | note | done |
|---|---|---|---|---|
| 1 | 110 | 計算機原理 | NULL | 0 |
| 2 | 111 | 計算機原理 | NULL | 0 |
| … | | | | |

沒設 DEFAULT 的 `note`，舊資料一律是 NULL；有設 DEFAULT 的 `done`，舊資料自動填 0。

接著把改名、刪欄位、表改名也各做一次（用一張新的 `my_ex`，只有 exam_id、year、subject 三欄）：

```sql
ALTER TABLE my_ex RENAME COLUMN subject TO subject_name;   -- ① 欄位改名
ALTER TABLE my_ex DROP COLUMN year;                        -- ② 刪除欄位
ALTER TABLE my_ex RENAME TO my_exam_list;                  -- ③ 表改名
```

| 步驟 | 之後查詢的結果 |
|---|---|
| ① 之後 `SELECT * FROM my_ex;` | 欄位變成 exam_id、year、**subject_name**，資料不變 |
| ② 之後 `SELECT * FROM my_ex;` | 只剩 exam_id、subject_name 兩欄，**year 欄的資料一起消失** |
| ③ 之後 `SELECT * FROM my_ex;` | ❌ `no such table: my_ex`：舊名稱已經不存在 |
| ③ 之後 `SELECT * FROM my_exam_list;` | ✅ 查得到，內容如下 |

| exam_id | subject_name |
|---|---|
| 1 | 計算機原理 |
| 2 | 計算機原理 |
| 3 | 網路概論 |
| 4 | 計算機原理 |
| 5 | 網路概論 |

⚠️ 改名之後，用舊名稱的 SQL 都會失敗：例如 `SELECT subject FROM my_exam_list;` 會出現 `no such column: subject`。所以正式環境改名前，要先找出所有用到舊名稱的程式。

> SQLite 的 ALTER 功能比較少。不支援的修改，要「建新表 → 複製資料 → 刪舊表 → 新表改名」。
> DB Browser 的 **Modify Table** 功能會自動幫你做這些步驟。

💼 **正式環境修改表結構要很小心**：
- 大表加欄位、改型態，可能鎖住整張表很久，影響線上服務
- 刪除欄位前，確認沒有程式在使用
- 結構變更要寫成腳本保存（稱為 **migration**），才能在測試環境和正式環境重複執行

## DROP：刪除物件

```sql
DROP TABLE 資料表;              -- 刪除整張表（結構＋資料）
DROP TABLE IF EXISTS 資料表;    -- 不存在也不會出錯
DROP INDEX 索引名稱;
DROP VIEW 檢視表名稱;
```

## TRUNCATE：清空資料表

```sql
TRUNCATE TABLE 資料表;
```
刪除全部資料，但保留表結構。

> ⚠️ SQLite **沒有 TRUNCATE**，用 `DELETE FROM 資料表;`（不加 WHERE）代替，
> SQLite 會自動最佳化成快速清空。在 SQLite 執行 `TRUNCATE TABLE ...` 會出現 `near "TRUNCATE": syntax error`。

## 🎯 DELETE vs TRUNCATE vs DROP（必考）

| | DELETE | TRUNCATE | DROP |
|---|---|---|---|
| 分類 | **DML** | **DDL** | **DDL** |
| 刪除什麼 | 資料（可以只刪部分） | **全部**資料 | 資料＋**表結構** |
| 可以加 WHERE | ✅ | ❌ | ❌ |
| 表還在嗎 | ✅ | ✅ | ❌ |
| 速度 | 慢（逐列刪除、逐列記錄 log） | **快**（直接釋放資料頁） | 快 |
| 可以 ROLLBACK | ✅ | 依資料庫而定（Oracle、MySQL 不行） | 依資料庫而定 |
| 觸發 DELETE Trigger | ✅ | ❌ | ❌ |
| 自動編號 | 不重設 | **重設**回起始值 | （表都沒了） |

### 實際操作一次

用 `my_ex`（5 筆考試資料）依序執行，每一步之後查詢看看：

| 步驟 | 執行 | 之後 `SELECT * FROM my_ex;` 的結果 |
|---|---|---|
| 1 | `DELETE FROM my_ex WHERE year = 113;` | 3 列（113 年的 2 筆被刪除，顯示「影響 2 列」） |
| 2 | `DELETE FROM my_ex;`（等同 TRUNCATE 的效果） | **0 列**，但表還在，欄位標題照樣顯示 |
| 3 | `DROP TABLE my_ex;` | **錯誤** `no such table: my_ex`：表本身不存在了 |

注意第 2、3 步的差別：「查到 0 列」和「查詢出錯」不一樣。

⚠️ **SQLite 的自動編號例外**：上表說 DELETE「不重設」自動編號，這是指一般資料庫，以及 SQLite 有加 `AUTOINCREMENT` 的欄位。SQLite 一般的 `INTEGER PRIMARY KEY` 是取「目前最大值＋1」，表清空後最大值不存在，就會從 1 重新開始。實際測試：

| 主鍵寫法 | 新增 a、b、c（id 1～3）→ `DELETE FROM` 全部刪除 → 再新增 d |
|---|---|
| `id INTEGER PRIMARY KEY` | d 的 id 是 **1** |
| `id INTEGER PRIMARY KEY AUTOINCREMENT` | d 的 id 是 **4** |

💡 **記法**：
- DELETE：用橡皮擦一筆一筆擦（可以只擦幾筆，擦錯可以復原）
- TRUNCATE：把整本筆記內頁撕掉，封面留著
- DROP：整本筆記丟掉

## 小測驗

1. 下列關於 TRUNCATE 與 DELETE 的比較，何者錯誤？
   (A) TRUNCATE 屬於 DDL，DELETE 屬於 DML
   (B) TRUNCATE 通常比 DELETE 快
   (C) TRUNCATE 可以搭配 WHERE 刪除部分資料
   (D) DROP 會連同表結構一起刪除

2. 要在 emp 表中新增一個 email 欄位，應使用？
   (A) `UPDATE emp ADD email VARCHAR(100);`
   (B) `ALTER TABLE emp ADD email VARCHAR(100);`
   (C) `INSERT INTO emp COLUMN email;`
   (D) `CREATE COLUMN email ON emp;`

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)**
</details>
