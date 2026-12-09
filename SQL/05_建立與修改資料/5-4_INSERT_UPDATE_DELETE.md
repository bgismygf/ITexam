# 5-4 INSERT、UPDATE、DELETE 🎯💼

## INSERT：新增資料

### 指定欄位（建議寫法）

```sql
INSERT INTO 資料表 (欄位1, 欄位2, ...)
VALUES (值1, 值2, ...);
```

- 沒列出的欄位會用 DEFAULT 值，沒有 DEFAULT 就是 NULL
- 💼 **一定要寫欄位名稱**：表結構改變（例如新增欄位）時，才不會出錯或塞錯欄位

### 不指定欄位

```sql
INSERT INTO 資料表 VALUES (值1, 值2, ...);
```
必須**依照欄位順序、提供所有欄位**的值。

在 `my_topics`（和 topics 結構相同的練習表：`topic_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE`，已有 7 個章節）上實際試：

| 執行 | 結果 |
|---|---|
| `INSERT INTO my_topics VALUES (8, '演算法');` | ✅ 新增成功：topic_id 8、name 演算法 |
| `INSERT INTO my_topics VALUES ('軟體工程');` | ❌ `table my_topics has 2 columns but 1 values were supplied`：表有 2 欄，只給了 1 個值 |
| `INSERT INTO my_topics VALUES ('軟體工程', 9);` | ❌ `datatype mismatch`：順序寫反，'軟體工程' 被塞進 topic_id |

⚠️ 第三句會出錯，是因為 `INTEGER PRIMARY KEY` 在 SQLite 一定要是整數。如果順序寫反的兩欄型態剛好都能接受（例如兩個都是 TEXT），資料庫**不會報錯**，資料就這樣存錯了。這就是建議一定要寫欄位名稱的原因。

### 一次新增多筆

```sql
INSERT INTO topics (name) VALUES ('雲端運算'), ('人工智慧'), ('軟體工程');
```

> 本課以下的結果，都是在題庫複本上，用 `my_` 開頭的練習表（例如 `CREATE TABLE my_questions AS SELECT * FROM questions;`）實際執行得到的，練習時也請用練習表，不要直接改題庫。

在 topics 的練習表上執行，前後比較：

| | 執行前 | 執行後 |
|---|---|---|
| 筆數 | 7（topic_id 1～7） | 10 |
| 新增的列 | | 8 雲端運算、9 人工智慧、10 軟體工程 |

topic_id 沒給值，自動接著目前最大的 7 往下編號。顯示「影響 3 列」。

### 從查詢結果新增

```sql
INSERT INTO 備份表 (欄位...)
SELECT 欄位... FROM 原表 WHERE 條件;
```

不寫 `VALUES`，改成一句 SELECT：SELECT 查出幾列，就新增幾列。範例：把答錯的作答紀錄存到「錯題本」練習表：

```sql
CREATE TABLE my_wrong (log_id INTEGER, question_id INTEGER, chosen TEXT);   -- 先建一張空表

INSERT INTO my_wrong (log_id, question_id, chosen)
SELECT log_id, question_id, chosen FROM practice_log WHERE is_correct = 0;

SELECT * FROM my_wrong;
```

INSERT 顯示「影響 5 列」，my_wrong 的內容：

| log_id | question_id | chosen |
|---|---|---|
| 2 | 2 | A |
| 4 | 8 | A |
| 6 | 13 | A |
| 8 | 16 | A |
| 10 | 22 | A |

- practice_log 的 10 筆中，`is_correct = 0` 的 5 筆被複製過來
- SELECT 的欄位**順序**要和 INSERT 列出的欄位一一對應（第 1 個對第 1 個），和欄位名稱無關
- 和 5-2 課的 `CREATE TABLE … AS SELECT` 不同：這裡是把資料加進**已經存在**的表

## UPDATE：修改資料

```sql
UPDATE 資料表
SET 欄位1 = 新值1, 欄位2 = 新值2
WHERE 條件;
```

```sql
UPDATE my_questions SET answer = 'C' WHERE question_id = 29;   -- 補上第 29 題的答案
UPDATE my_questions SET score = score + 0.5 WHERE exam_id = 1; -- 可以用原本的值計算
```

第一句（影響 1 列）：

| question_id | answer（執行前） | answer（執行後） |
|---|---|---|
| 29 | NULL | C |

第二句（影響 6 列）：

| question_id | score（執行前） | score（執行後） |
|---|---|---|
| 1 | 1.5 | 2.0 |
| 2 | 1.5 | 2.0 |
| 3 | 1.5 | 2.0 |
| 4 | 2.5 | 3.0 |
| 5 | 2.5 | 3.0 |
| 6 | 2.5 | 3.0 |

`score = score + 0.5` 是每一列各自拿**自己原本的值**加 0.5，不是全部設成同一個值。其他 24 題不受影響。

## DELETE：刪除資料

```sql
DELETE FROM 資料表 WHERE 條件;
```

範例：在作答紀錄的練習表 `my_log`（practice_log 的複本，10 筆）刪掉答錯的紀錄：

```sql
DELETE FROM my_log WHERE is_correct = 0;
```

顯示「影響 5 列」。執行前後比較：

| log_id | question_id | is_correct | 執行後 |
|---|---|---|---|
| 1 | 1 | 1 | 留下 |
| 2 | 2 | 0 | **刪除** |
| 3 | 4 | 1 | 留下 |
| 4 | 8 | 0 | **刪除** |
| 5 | 8 | 1 | 留下 |
| 6 | 13 | 0 | **刪除** |
| 7 | 14 | 1 | 留下 |
| 8 | 16 | 0 | **刪除** |
| 9 | 19 | 1 | 留下 |
| 10 | 22 | 0 | **刪除** |

WHERE 成立的列整列刪除，其他列不受影響。DELETE 刪的是**整列**，不能只刪某一欄（要清空某一欄，用 `UPDATE … SET 欄位 = NULL`）。

## ⚠️⚠️⚠️ 最重要的一件事：WHERE

**UPDATE 和 DELETE 忘記寫 WHERE，會改掉 / 刪掉整張表的資料！**

```sql
DELETE FROM practice_log;                     -- 💀 全部作答紀錄都不見了
UPDATE questions SET answer = 'A';            -- 💀 所有題目的答案都變成 A
```

在練習表上試一次 `DELETE FROM my_log;`（my_log 是 practice_log 的複本）：顯示「影響 10 列」，之後 `SELECT COUNT(*) FROM my_log;` 是 **0**。資料庫**不會**跳出「確定要刪除嗎？」，按下執行就刪了。

這是工作上最常見、後果最嚴重的錯誤之一。

### 💼 安全操作流程（養成習慣）

1. **先用 SELECT 確認範圍**
   ```sql
   SELECT * FROM my_questions WHERE exam_id = 1;     -- 確認是這 6 筆
   ```
2. **把 SELECT 改成 UPDATE / DELETE**，WHERE 條件不動
   ```sql
   UPDATE my_questions SET score = 2 WHERE exam_id = 1;
   ```
3. **看「影響的列數」是否跟步驟 1 一致**（DB Browser 會顯示「n rows affected」）
4. **正式環境**：先備份（`CREATE TABLE ... AS SELECT`），或包在交易中（第 7 單元），確認無誤才 COMMIT

## UPDATE 搭配子查詢

```sql
-- 把「被作答過的題目」配分加 0.5
UPDATE my_questions
SET score = score + 0.5
WHERE question_id IN (SELECT question_id FROM practice_log);
```

結果：影響 **9 列**（作答過的 9 題），舉幾題對照：

| question_id | 作答次數 | score（執行前） | score（執行後） |
|---|---|---|---|
| 1 | 1 | 1.5 | 2.0 |
| 3 | 0 | 1.5 | 1.5（沒作答過，不變） |
| 4 | 1 | 2.5 | 3.0 |
| 8 | **2** | 2.0 | **2.5**（只加一次） |

第 8 題作答過兩次，但 `IN` 只檢查「在不在清單裡」，所以只加一次 0.5。

## 💼 UPSERT：有就更新、沒有就新增

```sql
-- SQLite / PostgreSQL
INSERT INTO t (id, name) VALUES (1, '新名字')
ON CONFLICT (id) DO UPDATE SET name = excluded.name;
```

實際測試：表 t 原本只有 (1, '舊名字')，依序執行兩次 UPSERT：

| 執行 | id 是否已存在 | 動作 |
|---|---|---|
| `VALUES (1, '新名字') ON CONFLICT ...` | 存在 | 改成 UPDATE：把 name 改成「新名字」 |
| `VALUES (2, '第二筆') ON CONFLICT ...` | 不存在 | 正常 INSERT |

執行後：

| id | name |
|---|---|
| 1 | 新名字 |
| 2 | 第二筆 |

`excluded.name` 代表「這次想新增、但因為衝突沒新增成功的那個值」。
MySQL 用 `ON DUPLICATE KEY UPDATE`，SQL Server / Oracle 用 `MERGE`。

## 🎯 考試重點

- INSERT、UPDATE、DELETE 都屬於 **DML**
- 違反限制條件（主鍵重複、外來鍵不存在等）時，整句 SQL 會失敗，不會只寫入一部分

  實際測試：上面的表 t 已有 id 1、2，執行 `INSERT INTO t VALUES (3, 'a'), (1, 'dup'), (4, 'b');`，中間那筆 id 1 重複 → 錯誤 `UNIQUE constraint failed: t.id`。之後查詢 t，**還是只有 id 1、2**：沒問題的 id 3、4 也沒有寫入

## 小測驗

1. 執行 `DELETE FROM emp;` 的結果為？
   (A) 語法錯誤 (B) 刪除 emp 資料表 (C) 刪除 emp 的所有資料，但保留表結構 (D) 只刪除第一筆

2. 要將所有員工薪水調高 10%，下列何者正確？
   (A) `ALTER emp SET salary = salary * 1.1;`
   (B) `UPDATE emp SET salary = salary * 1.1;`
   (C) `UPDATE emp salary = salary * 1.1;`
   (D) `MODIFY emp SET salary = salary * 1.1;`

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)**
</details>
