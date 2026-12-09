# 2-2 GROUP BY 分組 🎯💼

## 觀念

上一課的彙總函數，是把**整張表**算成一個值。
如果想要「**每一份考試**各有幾題」，就要先**分組**，再對每一組彙總。

## 先看一個簡單例子：每班的人數和平均

用 2-1 課的 6 人成績表 `my_scores`（建表 SQL 見 2-1 課）：

| name | class | score |
|---|---|---|
| 小明 | A班 | 80 |
| 小華 | A班 | 90 |
| 小美 | A班 | NULL |
| 阿強 | B班 | 70 |
| 阿傑 | B班 | 60 |
| 阿美 | C班 | 90 |

**沒有 GROUP BY**：整張表算成一列（2-1 課）

```sql
SELECT COUNT(*), AVG(score) FROM my_scores;
```

| COUNT(*) | AVG(score) |
|---|---|
| 6 | 78.0 |

**有 GROUP BY class**：先依班級分成三堆，**每一堆各算一列**

```sql
SELECT class, COUNT(*) AS 人數, COUNT(score) AS 有成績, SUM(score) AS 總分, AVG(score) AS 平均
FROM my_scores
GROUP BY class;
```

分組的過程：

| 組 | 組裡的人 | 人數 | 有成績 | 總分 | 平均 |
|---|---|---|---|---|---|
| A班 | 小明 80、小華 90、小美 NULL | 3 | 2 | 170 | 170 ÷ 2 ＝ 85 |
| B班 | 阿強 70、阿傑 60 | 2 | 2 | 130 | 130 ÷ 2 ＝ 65 |
| C班 | 阿美 90 | 1 | 1 | 90 | 90 |

結果：

| class | 人數 | 有成績 | 總分 | 平均 |
|---|---|---|---|---|
| A班 | 3 | 2 | 170 | 85.0 |
| B班 | 2 | 2 | 130 | 65.0 |
| C班 | 1 | 1 | 90 | 90.0 |

- 6 列 → 3 列：**有幾組，結果就有幾列**
- 每一組各自套用 2-1 課的規則：A班的小美是 NULL，所以人數 3、有成績 2，平均的分母是 2
- SELECT 裡能放的只有兩種：**分組的欄位**（class），和**彙總函數**。為什麼不能放 name？見下面的「重要規則」

接下來用題庫看同樣的事：每份考試各有幾題。

## 用題庫做一次：每份考試的題數

```sql
SELECT exam_id, COUNT(*)
FROM questions
GROUP BY exam_id;
```

| exam_id | COUNT(*) |
|---|---|
| 1 | 6 |
| 2 | 7 |
| 3 | 6 |
| 4 | 6 |
| 5 | 5 |

## 圖解

```
questions 表                         GROUP BY exam_id           結果
┌─────────────┬─────────┐            ┌──────────────┐
│ question_id │ exam_id │    ───▶    │ exam_id = 1  │ 6 題   ─▶  1 | 6
│      1      │    1    │            │ (第1～6題)    │
│      2      │    1    │            ├──────────────┤
│     ...     │   ...   │            │ exam_id = 2  │ 7 題   ─▶  2 | 7
│      7      │    2    │            │ (第7～13題)   │
│     ...     │   ...   │            ├──────────────┤
└─────────────┴─────────┘            │     ...      │
                                     └──────────────┘
```

可以想成 Excel 的**樞紐分析表**：GROUP BY 的欄位是「列標籤」，彙總函數是「值」。

## 多欄位分組

```sql
SELECT year, subject, COUNT(*)
FROM exams
GROUP BY year, subject;
```
依「年度＋科目」的**組合**分組。

輸入資料（`exams` 表）：110 計算機原理、111 計算機原理、112 網路概論、113 計算機原理、113 網路概論，共 5 列。

比較只用 `year` 分組，和用 `year, subject` 分組：

`SELECT year, COUNT(*) FROM exams GROUP BY year;`（4 組）

| year | COUNT(*) |
|---|---|
| 110 | 1 |
| 111 | 1 |
| 112 | 1 |
| 113 | **2** |

`SELECT year, subject, COUNT(*) FROM exams GROUP BY year, subject;`（5 組）

| year | subject | COUNT(*) |
|---|---|---|
| 110 | 計算機原理 | 1 |
| 111 | 計算機原理 | 1 |
| 112 | 網路概論 | 1 |
| 113 | 網路概論 | 1 |
| 113 | 計算機原理 | 1 |

只用 year 分組時，113 年的兩份考試在同一組，數到 2；加上 subject 後，兩份考試的組合不同，拆成兩組，各 1。

## 🎯 重要規則（必考）

**有 GROUP BY 時，SELECT 裡只能放：**
1. **GROUP BY 裡的欄位**
2. **彙總函數**
3. 常數

```sql
-- ✅ 正確
SELECT exam_id, COUNT(*) FROM questions GROUP BY exam_id;

-- ❌ 錯誤：content 不在 GROUP BY 裡，也不是彙總函數
SELECT exam_id, content, COUNT(*) FROM questions GROUP BY exam_id;
```

為什麼？每一組只會產生**一列**結果。exam_id = 1 那組有 6 題，content 有 6 個不同的值，
資料庫不知道要顯示哪一個。

用 6 人成績表看最清楚：`SELECT class, name, COUNT(*) FROM my_scores GROUP BY class;`

| class | name | COUNT(*) | 這組其實有誰 |
|---|---|---|---|
| A班 | 小明 | 3 | 小明、小華、小美 |
| B班 | 阿強 | 2 | 阿強、阿傑 |
| C班 | 阿美 | 1 | 阿美 |

A班有 3 個名字，結果只能放一個，SQLite 挑了小明，小華和小美就這樣「消失」了。C班只有 1 人，name 剛好是對的，但這是巧合。

⚠️ SQLite 和舊版 MySQL 不會報錯，會隨便挑一個值，但這是**錯誤的寫法**，
換到 SQL Server、PostgreSQL、Oracle 會直接報錯。

在 SQLite 執行錯誤寫法的結果（content 只列前幾個字）：

| exam_id | content | COUNT(*) |
|---|---|---|
| 1 | 在關聯式資料庫中，用來唯…… | 6 |
| 2 | 交易的 ACID 特性中…… | 7 |
| 3 | OSI 七層模型中，負責…… | 6 |
| 4 | 下列何者可加快查詢速度，…… | 6 |
| 5 | HTTPS 預設使用的連…… | 5 |

每組 content 只顯示**其中一題**的內容（這次剛好是每組的第一題），另外幾題的內容都看不到。結果看起來很正常，所以這種錯誤特別難發現。

## NULL 的分組

GROUP BY 會把**所有 NULL 分在同一組**。

例如 `SELECT answer, COUNT(*) FROM questions GROUP BY answer;`：

| answer | COUNT(*) |
|---|---|
| NULL | 1 |
| A | 8 |
| B | 10 |
| C | 10 |
| D | 1 |

NULL 自成一組（第 29 題）。SQLite 把 NULL 當成最小值，所以排在最前面。

## 搭配 WHERE 和 ORDER BY

```sql
SELECT exam_id, COUNT(*) AS 題數
FROM questions
WHERE score >= 2          -- 1. 先篩選
GROUP BY exam_id          -- 2. 再分組
ORDER BY 題數 DESC;        -- 3. 最後排序
```

一步一步看：

| 步驟 | 動作 | 剩下的資料 |
|---|---|---|
| 1. WHERE | 去掉配分 1.5 的第 1、2、3 題 | 27 題 |
| 2. GROUP BY | 依 exam_id 分成 5 組 | exam 1 剩 3 題（第 4～6 題）、exam 2～5 不受影響 |
| 3. ORDER BY | 依題數由多到少 | 見下表 |

結果：

| exam_id | 題數 |
|---|---|
| 2 | 7 |
| 3 | 6 |
| 4 | 6 |
| 5 | 5 |
| 1 | 3 |

和本課開頭沒有 WHERE 的結果比較，只有 exam 1 從 6 題變成 3 題。exam 3、4 同樣是 6 題，誰在前面沒有保證。

## 💼 工作小技巧

GROUP BY 是做報表的核心，常見用法：
- 每月營業額：`GROUP BY 年, 月`
- 每個部門人數：`GROUP BY 部門`
- 找出重複資料：`GROUP BY 身分證字號 HAVING COUNT(*) > 1`（下一課）

## 小測驗

1. 下列 SQL 何者在標準 SQL 中是錯誤的？
   (A) `SELECT dept, COUNT(*) FROM emp GROUP BY dept;`
   (B) `SELECT dept, name, COUNT(*) FROM emp GROUP BY dept;`
   (C) `SELECT dept, MAX(salary) FROM emp GROUP BY dept;`
   (D) `SELECT COUNT(*) FROM emp GROUP BY dept;`

<details>
<summary>看答案</summary>

**(B)**。name 不在 GROUP BY 裡，也不是彙總函數。
(D) 雖然看不出是哪個部門，但語法是正確的。
</details>
