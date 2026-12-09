# 3-4 CROSS JOIN 與笛卡兒積 🎯

## 觀念

**CROSS JOIN（交叉合併）** 會把左表的**每一列**和右表的**每一列**都配對一次，
結果稱為**笛卡兒積（Cartesian Product）**。

```sql
SELECT * FROM 表A CROSS JOIN 表B;
-- 舊式寫法：
SELECT * FROM 表A, 表B;
```

## 圖解

```
表A (2 列)     表B (3 列)          A × B (2 × 3 = 6 列)
┌───┐          ┌───┐              ┌───┬───┐
│ 1 │          │ x │              │ 1 │ x │
│ 2 │          │ y │     ──▶      │ 1 │ y │
└───┘          │ z │              │ 1 │ z │
               └───┘              │ 2 │ x │
                                  │ 2 │ y │
                                  │ 2 │ z │
                                  └───┴───┘
```

### 用題庫實際跑一次

「113 年的 2 份考試」× 「前 3 個章節」（括號裡的子查詢是 4-1 課的內容，先把它們當成兩張小表）：

```sql
SELECT e.year, e.subject, t.name
FROM (SELECT * FROM exams WHERE year = 113) e
CROSS JOIN (SELECT * FROM topics WHERE topic_id <= 3) t;
```

輸入資料：

| e（2 列） | t（3 列） |
|---|---|
| 113 計算機原理 | 資料庫 |
| 113 網路概論 | 作業系統 |
| | 資料結構 |

結果（2 × 3 ＝ 6 列）：

| year | subject | name |
|---|---|---|
| 113 | 計算機原理 | 資料庫 |
| 113 | 計算機原理 | 作業系統 |
| 113 | 計算機原理 | 資料結構 |
| 113 | 網路概論 | 資料庫 |
| 113 | 網路概論 | 作業系統 |
| 113 | 網路概論 | 資料結構 |

CROSS JOIN **沒有 ON 條件**，不管兩邊有沒有關係，每一列都和另一邊的每一列配對。

## 🎯 計算公式（必考）

若表 A 有 **m 列、p 欄**，表 B 有 **n 列、q 欄**：

| | 結果 |
|---|---|
| 列數（Cardinality） | **m × n** |
| 欄數（Degree） | **p + q** |

例：exams（5 列 7 欄）× topics（7 列 2 欄）→ **35 列、9 欄**

實際執行 `SELECT * FROM exams CROSS JOIN topics;`，結果確實是 35 列，欄位依序是 exams 的 7 欄（exam_id、year、organizer、category、subject、question_count、wrong_penalty）加上 topics 的 2 欄（topic_id、name）。

## 🎯 JOIN 和笛卡兒積的關係

從理論上看，**INNER JOIN = 笛卡兒積 + 選擇（篩選）**：

```
A ⋈(條件) B  =  σ(條件)(A × B)
```

也就是先把所有組合列出來，再留下符合 ON 條件的。
（實際上資料庫不會真的這樣算，太慢了，但結果相同）

用 3-2 課的學生（4 人）和社團（3 個）實際看一次：

```sql
SELECT s.name, s.club_id AS 學生的社團, c.club_id AS 配對的社團, c.club_name
FROM my_students s CROSS JOIN my_clubs c;
```

結果是 4 × 3 ＝ **12 列**，最後一欄標出 ON 條件 `s.club_id = c.club_id` 是否成立：

| name | 學生的社團 | 配對的社團 | club_name | 條件成立？ |
|---|---|---|---|---|
| 小明 | 1 | 1 | 程式社 | ✅ |
| 小明 | 1 | 2 | 攝影社 | |
| 小明 | 1 | 3 | 熱舞社 | |
| 小華 | 1 | 1 | 程式社 | ✅ |
| 小華 | 1 | 2 | 攝影社 | |
| 小華 | 1 | 3 | 熱舞社 | |
| 小美 | 2 | 1 | 程式社 | |
| 小美 | 2 | 2 | 攝影社 | ✅ |
| 小美 | 2 | 3 | 熱舞社 | |
| 阿強 | NULL | 1 | 程式社 | |
| 阿強 | NULL | 2 | 攝影社 | |
| 阿強 | NULL | 3 | 熱舞社 | |

只留下 ✅ 的 3 列：小明｜程式社、小華｜程式社、小美｜攝影社，正好就是 3-2 課 INNER JOIN 的結果。阿強的 club_id 是 NULL，和任何值比較都不成立，所以 3 列全部被丟掉。

這也說明了**忘記寫 JOIN 條件**的後果：
```sql
SELECT * FROM questions, exams;   -- 忘了 WHERE 條件
-- 30 × 5 = 150 列，每題都跟每份考試配對，資料全錯
```

只看第 1 題的結果（`SELECT q.question_id, q.exam_id AS 題目的考試, e.exam_id AS 配對的考試, e.year ...`）：

| question_id | 題目的考試 | 配對的考試 | year |
|---|---|---|---|
| 1 | 1 | 1 | 110 |
| 1 | 1 | 2 | 111 ❌ |
| 1 | 1 | 3 | 112 ❌ |
| 1 | 1 | 4 | 113 ❌ |
| 1 | 1 | 5 | 113 ❌ |

第 1 題明明屬於 110 年的考試，卻同時出現在 5 個年度。只有第一列兩個 exam_id 相同，加上 `WHERE q.exam_id = e.exam_id` 就是把這一列留下、其他 4 列丟掉，這就是「INNER JOIN ＝ 笛卡兒積 ＋ 選擇」。
兩張 10 萬筆的表忘記條件，就會產生 100 億列，可能讓資料庫當掉。

## 💼 CROSS JOIN 的正當用途

雖然少用，但有些情況正好需要「所有組合」：
- 產生報表的骨架：每個月 × 每個部門，即使某月某部門沒有資料也要顯示一列
- 產生測試資料
- 每個學生 × 每個科目，建立空白成績表

## 小測驗

1. 關聯 R 有 4 個值組、3 個屬性；關聯 S 有 5 個值組、2 個屬性。R × S 的值組數和屬性數分別為？
   (A) 9、5 (B) 20、5 (C) 20、6 (D) 9、6

2. 下列何者等價於 R ⋈<sub>R.a = S.b</sub> S？
   (A) π<sub>a=b</sub>(R × S) (B) σ<sub>R.a = S.b</sub>(R × S) (C) R ∪ S (D) R − S

<details>
<summary>看答案</summary>

1. **(B)**。值組數 4 × 5 = 20，屬性數 3 + 2 = 5
2. **(B)**。合併 = 笛卡兒積 + 選擇
</details>
