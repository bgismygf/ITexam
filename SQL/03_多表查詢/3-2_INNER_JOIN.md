# 3-2 INNER JOIN 🎯💼

## 觀念

**JOIN（合併）** 是把兩張表依照某個條件「接起來」。

```sql
SELECT 欄位
FROM 表A
INNER JOIN 表B ON 表A.欄位 = 表B.欄位;
```

- `ON` 後面寫**合併條件**：兩張表靠哪個欄位對應
- `INNER` 可以省略，直接寫 `JOIN` 就是 INNER JOIN

## 先看一個簡單例子：學生和社團

兩張小表，學生表用 `club_id` 記錄參加哪個社團（本課和 3-3、4-2 課都用這兩張表）：

**my_students（學生）**

| sid | name | club_id |
|---|---|---|
| 1 | 小明 | 1 |
| 2 | 小華 | 1 |
| 3 | 小美 | 2 |
| 4 | 阿強 | NULL（沒參加社團） |

**my_clubs（社團）**

| club_id | club_name |
|---|---|
| 1 | 程式社 |
| 2 | 攝影社 |
| 3 | 熱舞社 |

注意兩個「對不上」的地方：**阿強**沒有社團、**熱舞社**沒有學生。

> 想自己跑的話，先執行下面這段建立資料（建表語法第 5 單元會教，現在照抄就好）：
> ```sql
> CREATE TABLE my_clubs (club_id INTEGER PRIMARY KEY, club_name TEXT);
> CREATE TABLE my_students (sid INTEGER PRIMARY KEY, name TEXT, club_id INTEGER);
> INSERT INTO my_clubs VALUES (1, '程式社'), (2, '攝影社'), (3, '熱舞社');
> INSERT INTO my_students VALUES (1, '小明', 1), (2, '小華', 1), (3, '小美', 2), (4, '阿強', NULL);
> ```

想列出「每個學生和他的社團名稱」，社團名稱在另一張表，所以要 JOIN：

```sql
SELECT s.name, c.club_name
FROM my_students s
INNER JOIN my_clubs c ON s.club_id = c.club_id;
```

（`s`、`c` 是資料表的別名，1-5 課教過，`s.name` 就是 my_students 的 name。）

JOIN 的過程：拿每個學生的 club_id，去社團表找相同 club_id 的那一列，接在後面：

| 學生 | 學生的 club_id | 在 my_clubs 找到 | 結果 |
|---|---|---|---|
| 小明 | 1 | 1 程式社 | ✅ 小明｜程式社 |
| 小華 | 1 | 1 程式社 | ✅ 小華｜程式社 |
| 小美 | 2 | 2 攝影社 | ✅ 小美｜攝影社 |
| 阿強 | NULL | 找不到（NULL = 任何值都不成立） | ❌ 不出現 |

結果：

| name | club_name |
|---|---|
| 小明 | 程式社 |
| 小華 | 程式社 |
| 小美 | 攝影社 |

- **3 列**：只有「兩邊都對得上」的資料才會出現
- 阿強（沒社團）不見了，熱舞社（沒學生）也不見了
- 程式社出現**兩次**：有兩個學生對到它，對到幾次就出現幾次
- 想把阿強或熱舞社也列出來，要用下一課的 **OUTER JOIN**

接下來用題庫做一次，觀念完全相同。

## 範例：題目加上年度和科目

```sql
SELECT questions.question_id, questions.content, exams.year, exams.subject
FROM questions
INNER JOIN exams ON questions.exam_id = exams.exam_id;
```

結果（共 30 列，每題一列，這裡列出 4 列）：

| question_id | content | year | subject |
|---|---|---|---|
| 1 | 在關聯式資料庫中，用來唯一識別每一筆資料的是？ | 110 | 計算機原理 |
| 2 | 下列何者屬於 DDL（資料定義語言）？ | 110 | 計算機原理 |
| 7 | 交易的 ACID 特性中，A 代表？ | 111 | 計算機原理 |
| 14 | OSI 七層模型中，負責路由選擇的是哪一層？ | 112 | 網路概論 |
| … | … | … | … |

- 前兩欄來自 questions，後兩欄來自 exams
- 第 1、2 題都屬於 exam 1，所以「110、計算機原理」重複出現兩次：拆表時只存一次的資料，JOIN 回來後會**重複顯示**在每一題
- 結果是 30 列，跟 questions 的列數一樣：每題都剛好對到 exams 的**一列**

### 用資料表別名縮短

```sql
SELECT q.question_id, q.content, e.year, e.subject
FROM questions AS q
JOIN exams AS e ON q.exam_id = e.exam_id;
```

💡 **習慣**：多表查詢時，**每個欄位都加上表的別名**（`q.`、`e.`），
一看就知道欄位來自哪張表，也能避免「欄位名稱不明確」的錯誤。

## 運作原理

```
questions                         exams
┌────┬─────────┐                  ┌─────────┬──────┐
│ id │ exam_id │                  │ exam_id │ year │
├────┼─────────┤                  ├─────────┼──────┤
│ 1  │    1    │ ─────────────▶   │    1    │ 110  │
│ 2  │    1    │ ─────────────▶   │    1    │ 110  │
│ 7  │    2    │ ─────────────▶   │    2    │ 111  │
└────┴─────────┘                  └─────────┴──────┘

對 questions 的每一列，去 exams 找 exam_id 相同的列，接在一起
```

## 🎯 INNER JOIN 只保留「兩邊都對得上」的資料

```
   表A        表B
  ┌────┐    ┌────┐
  │    │████│    │     INNER JOIN = 中間重疊的部分
  │    │████│    │
  └────┘    └────┘
```

如果某一列在另一張表找不到對應的資料，**就不會出現在結果中**。

例如：`questions JOIN practice_log`，從來沒被作答過的題目就不會出現。

實際跑一次：

```sql
SELECT q.question_id, p.log_id, p.is_correct
FROM questions q
JOIN practice_log p ON q.question_id = p.question_id;
```

輸入資料：

| 表 | 筆數 | 說明 |
|---|---|---|
| questions | 30 | 第 1～30 題 |
| practice_log | 10 | 作答過的題目是 1、2、4、8、8、13、14、16、19、22（第 8 題作答兩次） |

結果：**10 列**

| question_id | log_id | is_correct |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 0 |
| 4 | 3 | 1 |
| 8 | 4 | 0 |
| 8 | 5 | 1 |
| 13 | 6 | 0 |
| 14 | 7 | 1 |
| 16 | 8 | 0 |
| 19 | 9 | 1 |
| 22 | 10 | 0 |

- 30 題中只有 9 題被作答過，**另外 21 題對不到，全部消失**
- 第 8 題對到 2 筆作答紀錄，所以**出現兩次**。JOIN 的列數可能比原本的表多，也可能比較少
- 想保留沒作答過的題目，要用 3-3 課的 LEFT JOIN

## 一次 JOIN 多張表

```sql
SELECT q.question_id, q.content, t.name AS 章節
FROM questions q
JOIN question_topics qt ON q.question_id = qt.question_id
JOIN topics t           ON qt.topic_id   = t.topic_id;
```

一個接一個串下去。這是**多對多關係**的標準查法：
`questions ←→ question_topics ←→ topics`

輸入資料（以第 19、20 題為例）：

`question_topics`

| question_id | topic_id |
|---|---|
| 19 | 1 |
| 19 | 7 |
| 20 | 1 |

`topics`（只列用到的兩列）

| topic_id | name |
|---|---|
| 1 | 資料庫 |
| 7 | 資訊安全 |

結果（共 32 列，這裡只列第 19、20 題）：

| question_id | content | 章節 |
|---|---|---|
| 19 | 在輸入欄位中插入惡意 SQL 語法的攻擊稱為？ | 資料庫 |
| 19 | 在輸入欄位中插入惡意 SQL 語法的攻擊稱為？ | 資訊安全 |
| 20 | 下列何者可加快查詢速度，但會增加新增與修改資料的成本？ | 資料庫 |

- 第 19 題屬於兩個章節，所以出現**兩列**
- 30 題 JOIN 完變成 **32 列**：第 19 題和第 26 題各有兩個章節，各多出一列

## JOIN + WHERE + GROUP BY

JOIN 之後，就像一張大表，可以照常使用前兩個單元學的語法：

```sql
-- 每個章節各有幾題（顯示章節名稱）
SELECT t.name, COUNT(*) AS 題數
FROM question_topics qt
JOIN topics t ON qt.topic_id = t.topic_id
GROUP BY t.name
ORDER BY 題數 DESC;
```

結果：

| name | 題數 |
|---|---|
| 網路 | 9 |
| 資料庫 | 8 |
| 資料結構 | 4 |
| 計算機組織 | 4 |
| 資訊安全 | 3 |
| 程式語言 | 2 |
| 作業系統 | 2 |

加起來是 32，不是 30：第 19、26 題同時屬於兩個章節，在兩個章節裡都算一次。

## 舊式寫法（要看得懂）

```sql
SELECT q.content, e.year
FROM questions q, exams e
WHERE q.exam_id = e.exam_id;
```
結果跟 INNER JOIN 一樣。考試和舊系統裡常看到，但**新寫的 SQL 建議用 JOIN ... ON**，
因為合併條件和篩選條件分開，比較清楚，也比較不容易忘記寫條件。

忘記寫條件會怎樣？實際比較筆數：

| 寫法 | 筆數 |
|---|---|
| `FROM questions q, exams e WHERE q.exam_id = e.exam_id` | 30 |
| `FROM questions q, exams e`（忘了 WHERE） | **150**（30 × 5，每一題都和 5 份考試配對一次，見 3-4 課） |

## 🎯 考試重點

- **等值合併（Equi-Join）**：ON 條件用 `=`
- **自然合併（Natural Join）**：自動用**名稱相同的欄位**做等值合併，而且相同欄位只保留一個
  ```sql
  SELECT * FROM questions NATURAL JOIN exams;   -- 自動用 exam_id 合併
  ```
  結果有 30 列、**12** 欄：questions 的 6 欄加上 exams 的 7 欄，共同欄位 `exam_id` 只保留一個（6 ＋ 7 − 1 ＝ 12）。如果改用 `JOIN ... ON` 再 `SELECT *`，會是 13 欄，exam_id 出現兩次
  ⚠️ 工作上**不建議使用**：如果兩張表剛好有其他同名欄位（例如都有 `name`），會被意外當成合併條件
- 關聯代數符號：**⋈**

## 💼 工作小技巧

- **忘記寫 ON 條件**（或條件寫錯）會產生大量重複資料，這是最常見的 JOIN bug。
  JOIN 之後先用 `COUNT(*)` 確認筆數合不合理
- 合併用的欄位（通常是外來鍵）要建索引，否則大表 JOIN 會非常慢（第 8 單元）

## 小測驗

1. INNER JOIN 的結果包含哪些資料？
   (A) 左表所有資料 (B) 右表所有資料 (C) 兩表中能互相對應的資料 (D) 兩表所有資料

2. 自動以兩表中「名稱相同的欄位」做等值合併，並去除重複欄位的是？
   (A) CROSS JOIN (B) NATURAL JOIN (C) LEFT JOIN (D) SELF JOIN

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)**
</details>
