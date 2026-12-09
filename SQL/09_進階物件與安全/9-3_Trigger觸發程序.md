# 9-3 Trigger 觸發程序 🎯💼

## 觀念

**觸發程序（Trigger）** 是「**當某個事件發生時，自動執行的程式**」。

例如：
- **每次新增作答紀錄時** → 自動更新題目的作答次數
- **每次修改題目答案時** → 自動記錄修改歷史
- **每次刪除資料前** → 檢查是否允許刪除

💡 **類比**：家裡的感應燈，有人經過（事件）就自動開燈（動作）。

## 三要素（ECA 規則）

| 要素 | 說明 | 例子 |
|---|---|---|
| **事件**（Event） | 什麼操作觸發 | `INSERT`、`UPDATE`、`DELETE` |
| **條件**（Condition） | 符合什麼條件才執行（可省略） | `WHEN NEW.is_correct = 0` |
| **動作**（Action） | 要執行的 SQL | 更新統計、寫入紀錄 |

## 觸發時機

| 時機 | 說明 | 常見用途 |
|---|---|---|
| `BEFORE` | 在操作**之前**執行 | 檢查、修正要寫入的資料 |
| `AFTER` | 在操作**之後**執行 | 記錄歷史、更新其他表 |
| `INSTEAD OF` | **取代**原本的操作 | 讓 View 可以被更新 |

## NEW 與 OLD

在 Trigger 中可以取得「被修改的那一列」的資料：

| 事件 | `OLD`（修改前） | `NEW`（修改後） |
|---|:-:|:-:|
| INSERT | ❌ | ✅ |
| UPDATE | ✅ | ✅ |
| DELETE | ✅ | ❌ |

> SQL Server 不是用 OLD / NEW，而是用 `deleted` 和 `inserted` 兩張虛擬表。

## SQLite 語法

```sql
CREATE TRIGGER 名稱
AFTER INSERT ON practice_log
FOR EACH ROW
WHEN 條件               -- 可省略
BEGIN
    SQL 敘述;
    SQL 敘述;
END;
```

### 實際範例：答案修改紀錄（稽核紀錄）

在題庫複本上，對練習表 `my_questions`（questions 的複本）建一個 Trigger：答案被修改時，自動記下修改前後的值。

```sql
CREATE TABLE my_answer_audit (
    audit_id    INTEGER PRIMARY KEY,
    question_id INTEGER,
    old_answer  TEXT,
    new_answer  TEXT,
    changed_at  TEXT
);

CREATE TRIGGER trg_answer_audit
AFTER UPDATE OF answer ON my_questions      -- 事件：answer 欄位被 UPDATE
FOR EACH ROW
WHEN OLD.answer IS NOT NEW.answer           -- 條件：答案真的有變
BEGIN
    INSERT INTO my_answer_audit (question_id, old_answer, new_answer, changed_at)
    VALUES (OLD.question_id, OLD.answer, NEW.answer, datetime('now', 'localtime'));
END;
```

接著依序執行三句 UPDATE：

| # | 執行 | 影響幾列 | Trigger 寫了幾筆紀錄 |
|---|---|---|---|
| 1 | `UPDATE my_questions SET answer = 'C' WHERE question_id = 29;` | 1 | 1 筆（NULL → C） |
| 2 | `UPDATE my_questions SET answer = 'A' WHERE question_id = 28;` | 1 | **0 筆**：第 28 題原本就是 A，WHEN 條件不成立 |
| 3 | `UPDATE my_questions SET answer = 'B' WHERE exam_id = 1;` | 6 | **3 筆**：第 1、3、4 題原本就是 B，只有第 2、5、6 題真的變了 |

`SELECT audit_id, question_id, old_answer, new_answer FROM my_answer_audit;` 的結果（changed_at 是執行當下的時間，省略）：

| audit_id | question_id | old_answer | new_answer |
|---|---|---|---|
| 1 | 29 | NULL | C |
| 2 | 2 | C | B |
| 3 | 5 | C | B |
| 4 | 6 | C | B |

- 執行 UPDATE 的人什麼都沒多做，紀錄是 Trigger **自動**寫進去的
- `FOR EACH ROW`：第 3 句影響 6 列，Trigger 被觸發 6 次，WHEN 再篩掉其中 3 次
- ⚠️ 條件用 `IS NOT` 而不是 `<>`：第 29 題原本是 NULL，`NULL <> 'C'` 是 UNKNOWN（1-6 課），用 `<>` 的話第 1 筆紀錄就**不會被寫入**。`IS NOT` 會把 NULL 當成一般的值來比較

## 🎯 列層級 vs 敘述層級

| | 列層級（Row-level） | 敘述層級（Statement-level） |
|---|---|---|
| 執行次數 | 每**一列**被影響就執行一次 | 每**一句 SQL** 只執行一次 |
| 語法 | `FOR EACH ROW` | `FOR EACH STATEMENT` |
| 例子 | `UPDATE` 改了 100 列 → 執行 100 次 | `UPDATE` 改了 100 列 → 執行 1 次 |

SQLite 只支援列層級；SQL Server 的 Trigger 是敘述層級。

## 💼 常見用途

1. **稽核紀錄（Audit Log）**：記錄誰、什麼時候、改了什麼。**政府機關、國營事業很常要求**
2. **維持衍生資料一致**：例如 6-7 課的反正規化欄位自動更新
3. **複雜的完整性檢查**：CHECK 做不到的跨表檢查
4. **自動填值**：例如自動設定 `updated_at`

## ⚠️ 注意事項

- Trigger 是「**看不見的程式**」：別人修改資料時，不知道背後會自動做了什麼事，
  **除錯困難**
- Trigger 中再觸發其他 Trigger（連鎖觸發），可能造成效能問題甚至無限迴圈
- 大量資料操作時，列層級 Trigger 會執行非常多次，**拖慢效能**
- 💼 原則：**能用限制條件（CHECK、FK）就不要用 Trigger**；業務邏輯盡量放在應用程式

## 小測驗

1. 在 UPDATE 觸發程序中，要取得「修改前」的資料，應使用？
   (A) NEW (B) OLD (C) BEFORE (D) INSERTED

2. 下列何者不是觸發程序的觸發事件？
   (A) INSERT (B) UPDATE (C) DELETE (D) SELECT

3. 讓原本不可更新的 View 可以接受 INSERT，可使用哪一種觸發程序？
   (A) BEFORE (B) AFTER (C) INSTEAD OF (D) FOR EACH STATEMENT

<details>
<summary>看答案</summary>

1. **(B)**
2. **(D)**。SELECT 不會觸發 Trigger
3. **(C)**
</details>
