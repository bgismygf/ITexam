# 1-6 NULL 與三值邏輯 🎯

## 🔰 初學者版：先看這裡

> 第一次讀這課，先讀完這一段，看懂了再往下讀完整版。
> 整段都用同一個比喻：**一個沒寫分數的考卷**。

### 1. NULL = 「不知道」

小明的考卷分數欄空白，代表「**不知道他考幾分**」。這不是 0 分，也不是「沒有分數」這段文字。資料庫把這種「不知道」叫 **NULL**。

### 2. 「不知道」拿去算，結果還是「不知道」

- 小明的分數 + 5 分 = ？ → 還是**不知道**
- 所以 `NULL + 5` 的結果是 `NULL`

### 3. 「不知道」拿去比，結果也是「不知道」

問：「小明考 60 分嗎？」答案不是「是」也不是「不是」，而是「**不知道**」。

所以 SQL 的判斷有**三種結果**：TRUE（是）、FALSE（不是）、**UNKNOWN（不知道）**，這就叫「三值邏輯」。

### 4. WHERE 只留下「確定是」的資料

`WHERE` 篩選時，**只留 TRUE**。FALSE 和 UNKNOWN 都會被丟掉。

所以要找「分數空白的人」，**不能寫** `= NULL`（結果永遠是 UNKNOWN），要寫：

```sql
WHERE score IS NULL     -- ✅ 正確
WHERE score = NULL      -- ❌ 永遠查不到
```

### 5. AND、OR 遇到「不知道」

把 UNKNOWN 想成「可能是 TRUE，也可能是 FALSE」：

- `FALSE AND 不知道` → 不管是什麼，一定是 **FALSE**
- `TRUE OR 不知道` → 不管是什麼，一定是 **TRUE**
- 其他情況答案要看「不知道」是什麼，所以是 **UNKNOWN**

### 初學者的閱讀順序

| 順序 | 讀哪一節 | 說明 |
|---|---|---|
| 1 | NULL 是什麼、規則 1、規則 2 | 對照上面第 1～3 點 |
| 2 | WHERE 只保留 TRUE 的列 | **最重要**，記住要用 `IS NULL` |
| 3 | 三值邏輯真值表 | 必考。先用上面第 5 點的記法理解，再看表格 |
| 4 | 處理 NULL 的工具 | 記住 `COALESCE` 可以把 NULL 換成別的值 |
| 5 | 預告：NULL 在其他地方的行為 | **第一次可以先跳過**，後面的課會再教 |

### 初學者小測驗

1. NULL 代表什麼？
   (A) 0 (B) 空字串 (C) 不知道
2. 要找出 answer 欄位是 NULL 的資料，應該怎麼寫？
   (A) `WHERE answer = NULL` (B) `WHERE answer IS NULL`
3. `FALSE AND UNKNOWN` 的結果是？
   (A) FALSE (B) UNKNOWN

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)** 用 `=` 比較 NULL，結果永遠是 UNKNOWN
3. **(A)** 有 FALSE 的 AND，一定是 FALSE
</details>

---

以下是**完整版**（考試程度）。

NULL 是 SQL 裡最容易出錯的觀念，也是考試愛考的陷阱。

## NULL 是什麼

**NULL 代表「未知」或「不適用」**，不是 0，也不是空字串 `''`。

例如題庫第 29 題的 `answer` 是 NULL，意思是「答案還不知道」。

## 規則 1：NULL 參與運算，結果都是 NULL

```sql
SELECT NULL + 1;      -- NULL
SELECT NULL * 0;      -- NULL
SELECT 'A' || NULL;   -- NULL（文字串接也一樣）
```

在 SQLite 一次執行 `SELECT NULL + 1, NULL * 0, 'A' || NULL;` 的結果：

| NULL + 1 | NULL * 0 | 'A' \|\| NULL |
|---|---|---|
| NULL | NULL | NULL |

連 `NULL * 0` 都是 NULL，不是 0：「不知道的數字」乘 0 雖然一定是 0，但 SQL 的規則是只要有 NULL 參與，結果就是 NULL。

（例外：Oracle 的 `||` 會把 NULL 當成空字串，結果是 `'A'`，見 1-1 課。）

想像成：「一個不知道的數字加 1」，結果還是「不知道」。

## 規則 2：NULL 參與比較，結果是 UNKNOWN

SQL 的邏輯不是只有 TRUE 和 FALSE，而是有**三個值**：

| 值 | 意思 |
|---|---|
| TRUE | 成立 |
| FALSE | 不成立 |
| **UNKNOWN** | 不知道（只要跟 NULL 比較就會出現） |

```sql
NULL = 1       -- UNKNOWN
NULL = NULL    -- UNKNOWN（兩個未知不一定相等！）
NULL <> 1      -- UNKNOWN
```

在 SQLite 執行 `SELECT NULL = 1, NULL = NULL, NULL <> 1;` 的結果：

| NULL = 1 | NULL = NULL | NULL <> 1 |
|---|---|---|
| NULL | NULL | NULL |

SQLite 沒有獨立的 UNKNOWN 值，**用 NULL 顯示 UNKNOWN**（TRUE 顯示成 1、FALSE 顯示成 0）。看到比較結果是 NULL，就代表 UNKNOWN。

### ⭐ WHERE 只保留 TRUE 的列

**FALSE 和 UNKNOWN 的列都會被排除。** 這就是為什麼：

```sql
WHERE answer = NULL      -- 永遠是 UNKNOWN，查不到資料
WHERE answer IS NULL     -- ✅ 正確
WHERE answer <> 'A'      -- 第 29 題不會出現（NULL <> 'A' 是 UNKNOWN）
```

用題庫算算看（30 題：A 有 8 題、NULL 有 1 題，其他 21 題是 B、C、D）：

| 寫法 | 查出幾題 | 說明 |
|---|---|---|
| `WHERE answer = NULL` | 0 | 每一列的結果都是 UNKNOWN |
| `WHERE answer IS NULL` | 1 | 第 29 題 |
| `WHERE answer <> 'A'` | **21** | 不是 30 − 8 = 22。第 29 題的 `NULL <> 'A'` 是 UNKNOWN，被排除 |
| `WHERE answer <> 'A' OR answer IS NULL` | 22 | 想把 NULL 也算進來，要另外寫 `IS NULL` |

## 🎯 三值邏輯真值表（必考）

### AND：有 FALSE 就是 FALSE

| AND | TRUE | FALSE | UNKNOWN |
|---|---|---|---|
| **TRUE** | TRUE | FALSE | UNKNOWN |
| **FALSE** | FALSE | FALSE | FALSE |
| **UNKNOWN** | UNKNOWN | FALSE | UNKNOWN |

### OR：有 TRUE 就是 TRUE

| OR | TRUE | FALSE | UNKNOWN |
|---|---|---|---|
| **TRUE** | TRUE | TRUE | TRUE |
| **FALSE** | TRUE | FALSE | UNKNOWN |
| **UNKNOWN** | TRUE | UNKNOWN | UNKNOWN |

### NOT

| x | NOT x |
|---|---|
| TRUE | FALSE |
| FALSE | TRUE |
| UNKNOWN | UNKNOWN |

💡 **記法**：把 UNKNOWN 想成「可能是 TRUE，也可能是 FALSE」：
- `FALSE AND ?`：不管 ? 是什麼，一定是 FALSE
- `TRUE OR ?`：不管 ? 是什麼，一定是 TRUE
- 其他情況答案取決於 ?，所以是 UNKNOWN

## 處理 NULL 的工具

### COALESCE：遇到 NULL 時用替代值

```sql
SELECT COALESCE(answer, '未輸入') FROM questions;
-- answer 有值就顯示原值，NULL 就顯示「未輸入」
```

結果（加上 question_id、answer 方便對照，只列第 27～30 題）：

| question_id | answer | COALESCE(answer, '未輸入') |
|---|---|---|
| 27 | B | B |
| 28 | A | A |
| 29 | NULL | 未輸入 |
| 30 | A | A |

只有第 29 題被換掉，資料表裡的 answer 仍然是 NULL。

`COALESCE(a, b, c, ...)` 會回傳**第一個不是 NULL** 的值。這是標準 SQL，各家資料庫都支援。

💼 各家也有自己的函數：SQLite / MySQL 的 `IFNULL()`、SQL Server 的 `ISNULL()`、Oracle 的 `NVL()`，
功能類似，但建議用 `COALESCE`，換資料庫也能用。

### NULLIF：兩值相等時回傳 NULL

```sql
SELECT NULLIF(a, b);   -- a = b 時回傳 NULL，否則回傳 a
```
常用來避免除以 0：`total / NULLIF(count, 0)`

在 SQLite 執行 `SELECT NULLIF(5, 5), NULLIF(5, 3), 10 / NULLIF(0, 0);` 的結果：

| NULLIF(5, 5) | NULLIF(5, 3) | 10 / NULLIF(0, 0) |
|---|---|---|
| NULL | 5 | NULL |

- `NULLIF(5, 5)`：兩值相等，回傳 NULL
- `NULLIF(5, 3)`：不相等，回傳第一個值 5
- `10 / NULLIF(0, 0)`：分母變成 NULL，結果是 NULL，不會變成「除以 0」
- 💼 SQLite 的 `10 / 0` 本身也會回傳 NULL，但 SQL Server、PostgreSQL 等會直接報錯，所以寫 `NULLIF` 的習慣在其他資料庫才真正派上用場

## 預告：NULL 在其他地方的行為

| 情境 | NULL 的處理 | 在哪一課 |
|---|---|---|
| `COUNT(*)` | 算進去 | 2-1 |
| `COUNT(欄位)`、`SUM`、`AVG` | **忽略 NULL** | 2-1 |
| `GROUP BY` | 所有 NULL 分在同一組 | 2-2 |
| `NOT IN` 清單中有 NULL | 結果變成空的 | 4-2 |
| `UNIQUE` 限制 | 大部分資料庫允許多個 NULL | 5-3 |
| `PRIMARY KEY` | 不允許 NULL | 5-3 |

## 小測驗

1. 在 SQL 三值邏輯中，`UNKNOWN OR TRUE` 的結果是？
   (A) TRUE (B) FALSE (C) UNKNOWN (D) NULL

2. `UNKNOWN AND TRUE` 的結果是？
   (A) TRUE (B) FALSE (C) UNKNOWN (D) 語法錯誤

3. 資料表 T 的欄位 x 的值為 1、2、NULL。執行 `SELECT * FROM T WHERE x <> 1;` 會回傳幾筆？
   (A) 0 (B) 1 (C) 2 (D) 3

<details>
<summary>看答案</summary>

1. **(A)** 有 TRUE 就是 TRUE
2. **(C)** 結果取決於 UNKNOWN 的實際值
3. **(B)** 只有 x = 2 那筆。`NULL <> 1` 是 UNKNOWN，會被排除
</details>
