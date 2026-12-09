# 1-3 BETWEEN、IN、LIKE、IS NULL 🎯💼

這四個是 `WHERE` 裡最常用的「特殊條件」，可以讓條件寫得更簡潔。

## BETWEEN：範圍

```sql
WHERE year BETWEEN 111 AND 113
-- 等同於
WHERE year >= 111 AND year <= 113
```

🎯 **重點**：`BETWEEN` **包含頭尾兩端**（111 和 113 都算）。

`NOT BETWEEN` 則是範圍以外：
```sql
WHERE year NOT BETWEEN 111 AND 113   -- 小於 111 或大於 113
```

用 `exams` 表實際跑（`SELECT exam_id, year, subject FROM exams WHERE ...`）：

| exam_id | year | subject | `BETWEEN 111 AND 113` | `NOT BETWEEN 111 AND 113` |
|---|---|---|---|---|
| 1 | 110 | 計算機原理 | | 查出來 |
| 2 | 111 | 計算機原理 | 查出來 | |
| 3 | 112 | 網路概論 | 查出來 | |
| 4 | 113 | 計算機原理 | 查出來 | |
| 5 | 113 | 網路概論 | 查出來 | |
| **筆數** | | | **4** | **1** |

111 和 113 這兩個邊界值都被 `BETWEEN` 查出來，證明頭尾都包含。兩種寫法的結果剛好互補，加起來是全部 5 列。

## IN：列舉多個值

```sql
WHERE exam_id IN (1, 3, 5)
-- 等同於
WHERE exam_id = 1 OR exam_id = 3 OR exam_id = 5
```

結果（`SELECT exam_id, year, subject FROM exams WHERE exam_id IN (1, 3, 5)`）：

| exam_id | year | subject |
|---|---|---|
| 1 | 110 | 計算機原理 |
| 3 | 112 | 網路概論 |
| 5 | 113 | 網路概論 |

`NOT IN` 則是「不在清單裡」：
```sql
WHERE answer NOT IN ('A', 'B')
```

輸入資料：`questions` 表 30 題的答案分布

| answer | 題數 |
|---|---|
| A | 8 |
| B | 10 |
| C | 10 |
| D | 1 |
| NULL（第 29 題還沒輸入答案） | 1 |

結果（`SELECT question_id, answer FROM questions WHERE answer NOT IN ('A', 'B')`）：

| question_id | answer |
|---|---|
| 2 | C |
| 5 | C |
| 6 | C |
| 12 | C |
| 15 | C |
| 16 | C |
| 19 | C |
| 22 | C |
| 23 | C |
| 24 | D |
| 26 | C |

共 **11** 筆，也就是 C 的 10 題加 D 的 1 題。⚠️ 第 29 題答案是 NULL，它「不是 A 也不是 B」，卻**沒有被查出來**：NULL 和任何值比較的結果都是「未知」，WHERE 只留下結果為「是」的列（1-6 課說明）。

## LIKE：模糊比對文字

用**萬用字元**比對部分文字：

| 萬用字元 | 意思 | 範例 | 符合 |
|---|---|---|---|
| `%` | 任意長度（含 0 個字）的任何字元 | `'%資料%'` | 含有「資料」的文字 |
| `_` | **剛好一個**任意字元 | `'_PS'` | 3 個字、後兩個是 PS |

常見用法：

| 寫法 | 意思 |
|---|---|
| `LIKE '下列%'` | 以「下列」**開頭** |
| `LIKE '%？'` | 以「？」**結尾** |
| `LIKE '%TCP%'` | **含有** TCP |
| `LIKE '__'` | 剛好 **2 個字** |

實際跑一次「以『下列』開頭」：

```sql
SELECT question_id, content FROM questions
WHERE content LIKE '下列%';
```

結果：

| question_id | content |
|---|---|
| 2 | 下列何者屬於 DDL（資料定義語言）？ |
| 6 | 下列何者為揮發性記憶體？ |
| 12 | 下列何者通常以直譯方式執行？ |
| 16 | 下列哪一個協定提供可靠的、連線導向的傳輸？ |
| 20 | 下列何者可加快查詢速度，但會增加新增與修改資料的成本？ |
| 22 | 下列排序法中，平均時間複雜度為 O(n log n) 的是？ |

30 題中只有這 6 題的**開頭**是「下列」。如果改成 `'%下列%'`，題目中間出現「下列」的也會被查出來（目前題庫剛好沒有這種題目，所以結果一樣是 6 題）。

**「含有」：`%` 放兩邊**

```sql
SELECT question_id, content FROM questions
WHERE content LIKE '%記憶體%';
```

| question_id | content |
|---|---|
| 6 | 下列何者為揮發性記憶體？ |
| 21 | 作業系統的虛擬記憶體通常利用哪一種技術實作？ |

「記憶體」出現在中間或結尾都符合。（上面表格中的 `'%TCP%'` 在目前的題庫查不到任何一題，結果是 0 列；`'%？'` 則 30 題全部符合，因為每一題都以「？」結尾。）

**`%` 和 `_` 的差別**：用 topics 的 7 個章節名稱（資料庫、作業系統、資料結構、網路、計算機組織、程式語言、資訊安全）比較：

| 寫法 | 結果 | 說明 |
|---|---|---|
| `name LIKE '資料%'` | 資料庫、資料結構 | `%` 可以代表任意個字：「庫」1 個字、「結構」2 個字都符合 |
| `name LIKE '資料_'` | 資料庫 | `_` **剛好 1 個字**：「資料結構」後面有 2 個字，不符合 |
| `name LIKE '__'` | 網路 | 兩個 `_`＝剛好 2 個字，7 個名稱中只有「網路」是 2 個字 |

⚠️ **大小寫**：SQLite 的 `LIKE` 對英文字母**不分大小寫**；MySQL 通常也不分；PostgreSQL 分大小寫（要用 `ILIKE`）。

💡 **類比**：Windows 搜尋檔案時的 `*.txt`，`*` 就像 SQL 的 `%`。

## IS NULL：判斷空值

```sql
WHERE answer IS NULL       -- ✅ 正確
WHERE answer = NULL        -- ❌ 永遠查不到任何資料！
WHERE answer IS NOT NULL   -- 有值的資料
```

用 `questions` 表實際跑三種寫法（30 題中只有第 29 題的 answer 是 NULL）：

| 寫法 | 結果 |
|---|---|
| `WHERE answer IS NULL` | 1 筆：第 29 題 |
| `WHERE answer = NULL` | **0 筆**，而且**不會出現錯誤訊息** |
| `WHERE answer IS NOT NULL` | 29 筆：第 29 題以外的全部 |

🎯 **必考**：判斷 NULL **一定要用 `IS NULL`**，不能用 `= NULL`。
原因是 NULL 代表「未知」，「未知等不等於未知」的答案還是「未知」，不是「是」。
1-6 課會詳細說明。

## 💼 工作小技巧

- `LIKE '%關鍵字%'`（開頭就是 %）**無法使用索引**，資料量大時會很慢。
  `LIKE '關鍵字%'`（開頭固定）則可以用索引（第 8 單元）
- `IN` 清單很長（例如上千個值）時，效能可能不好，可以改用 JOIN 或子查詢（第 3、4 單元）
- ⚠️ `NOT IN` 的清單裡如果有 NULL，結果會是**空的**，這是很常見的 bug（第 4-2 課）

## 小測驗

1. `WHERE score BETWEEN 2 AND 3` 會包含哪些分數？
   (A) 2 < score < 3 (B) 2 <= score < 3 (C) 2 < score <= 3 (D) 2 <= score <= 3

2. 要找出姓名第二個字是「明」的人，條件應該寫？
   (A) `LIKE '%明%'` (B) `LIKE '_明%'` (C) `LIKE '明%'` (D) `LIKE '%明'`

3. 要查出電話欄位（phone）沒有資料的員工，條件應該寫？
   (A) `phone = NULL` (B) `phone IS NULL` (C) `phone = ''` (D) `phone = 0`

<details>
<summary>看答案</summary>

1. **(D)** BETWEEN 包含頭尾
2. **(B)** `_` 代表第一個字（任意），接著是「明」，後面 `%` 是任意長度
3. **(B)** 判斷 NULL 要用 IS NULL
</details>
