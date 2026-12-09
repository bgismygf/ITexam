# 1-5 DISTINCT 與欄位別名 AS 🎯💼

## DISTINCT：去除重複

```sql
SELECT subject FROM exams;
SELECT DISTINCT subject FROM exams;
```

結果對照：

| `SELECT subject`（5 筆） | `SELECT DISTINCT subject`（2 筆） |
|---|---|
| 計算機原理 | 計算機原理 |
| 計算機原理 | 網路概論 |
| 網路概論 | |
| 計算機原理 | |
| 網路概論 | |

5 筆裡只有 2 種不同的值，`DISTINCT` 每種只留一筆。

### DISTINCT 作用在「整列」

```sql
SELECT DISTINCT year, subject FROM exams;
```
這裡是把「年度＋科目」的**組合**當成一個整體去重複，不是只對 year 去重複。
`DISTINCT` 只能寫在 `SELECT` 後面的第一個位置。

實際跑一次，比較只選一欄和選兩欄：

| `SELECT DISTINCT year`（4 筆） | `SELECT DISTINCT year, subject`（5 筆） |
|---|---|
| 110 | 110／計算機原理 |
| 111 | 111／計算機原理 |
| 112 | 112／網路概論 |
| 113 | 113／計算機原理 |
| | 113／網路概論 |

- 只選 `year`：兩個 113 重複，剩一個，共 4 筆
- 選 `year, subject`：113／計算機原理 和 113／網路概論 是**不同的組合**，兩筆都保留，共 5 筆，跟沒加 DISTINCT 一樣

### NULL 也算一個值

`DISTINCT` 會把所有 NULL 視為相同，只保留一個。

例如 `SELECT DISTINCT answer FROM questions;` 的結果是 B、C、A、D、NULL 共 **5** 筆：NULL（第 29 題）也算一種值，列在結果中。（沒有 ORDER BY，所以順序沒有保證。）

## 🎯 考試重點：SQL 與關聯代數的差異

- **關聯代數**的投影 π **會自動去除重複**（因為關聯是「集合」，集合沒有重複元素）
- **SQL** 的 `SELECT` **預設不去除重複**，要加 `DISTINCT` 才會

也就是說：
- `SELECT DISTINCT subject FROM exams` ＝ π<sub>subject</sub>(exams)
- `SELECT subject FROM exams` 的結果是「多重集合（bag / multiset）」

## AS：欄位別名

替查詢結果的欄位取一個比較好懂的名字：

```sql
SELECT year AS 年度, subject AS 科目
FROM exams;
```

結果：

| 年度 | 科目 |
|---|---|
| 110 | 計算機原理 |
| 111 | 計算機原理 |
| 112 | 網路概論 |
| 113 | 計算機原理 |
| 113 | 網路概論 |

資料和 `SELECT year, subject` 完全一樣，只有**欄位標題**換成了中文。

- `AS` 可以省略：`SELECT year 年度 FROM exams;`（但建議寫出來，比較清楚）
- 別名有空白或特殊字元時，用雙引號包起來：`AS "考試 年度"`（原因見下一節）
- 計算出來的欄位特別需要別名，否則欄名會是一長串算式：
  ```sql
  SELECT question_id, score * 2 AS double_score FROM questions;
  ```
  結果（前 3 列）：

  | question_id | double_score |
  |---|---|
  | 1 | 3.0 |
  | 2 | 3.0 |
  | 3 | 3.0 |

  1-1 課沒加別名時，第二欄的標題是 `score * 2`，現在變成 `double_score`

### 🎯 單引號 vs 雙引號

SQL 的兩種引號**意思完全不同**：

| 引號 | 代表 | 例子 |
|---|---|---|
| 單引號 `'…'` | **文字資料**（值） | `'年'`、`'網路概論'` |
| 雙引號 `"…"` | **名稱**（欄位、別名、資料表） | `"考試 年度"`、`"year"` |

逐段看這個例子：

```sql
SELECT year || '年' AS "考試 年度" FROM exams;
```

| 片段 | 是什麼 | 說明 |
|---|---|---|
| `year` | 名稱（欄位） | 沒有空白，不用加引號 |
| `'年'` | 文字資料 | 要接到年度後面的「年」字，所以用**單引號** |
| `\|\|` | 串接 | 1-1 課 |
| `"考試 年度"` | 名稱（別名） | 中間有空白，要用**雙引號**包起來，SQL 才知道這是一個名稱 |

結果：

| 考試 年度 |
|---|
| 110年 |
| 111年 |
| 112年 |
| 113年 |
| 113年 |

（113 年有兩份考試，所以出現兩次；要去掉重複就加 `DISTINCT`。）

**引號用錯會怎樣**：

```sql
SELECT "year" FROM exams;   -- 110、111……：雙引號是名稱，取出 year 欄位的值
SELECT 'year' FROM exams;   -- year、year……：單引號是文字，每列都顯示「year」這四個字母
SELECT year 考試 年度 FROM exams;   -- ❌ 語法錯誤：有空白的別名沒加雙引號
```

實際結果（前兩列）：

| 寫法 | 欄位標題 | 第 1 列 | 第 2 列 |
|---|---|---|---|
| `SELECT "year"` | year | 110 | 111 |
| `SELECT 'year'` | 'year' | year | year |
| `SELECT year 考試 年度` | 錯誤訊息：`near "年度": syntax error` | | |

⚠️ **各家資料庫的例外**

| 情況 | 說明 |
|---|---|
| **MySQL** | 預設把雙引號當**文字**，名稱要用反引號 `` `考試 年度` `` |
| **SQL Server** | 名稱也可以用中括號 `[考試 年度]` |
| **別名用單引號** | `AS '年度'` 在 SQLite、MySQL 可以執行，但不符合標準，不要依賴 |
| **SQLite 的相容模式** | 為了相容舊程式，有些 SQLite 工具在找不到這個名稱時，會把雙引號**改當成文字**，結果看起來正常，其實寫錯了（Node 內建的 SQLite 會直接報錯 `no such column`）。所以 WHERE 比較文字時，一定用單引號：`WHERE subject = '網路概論'` |

💡 記法：**資料用單引號，名稱用雙引號**。

### 資料表也可以取別名

```sql
SELECT q.question_id, q.content
FROM questions AS q;
```
現在看起來多此一舉，但到第 3 單元**多表查詢**時會大量使用。

### ⚠️ 別名能用在哪裡

| 子句 | 能不能用 SELECT 的欄位別名 |
|---|---|
| `ORDER BY` | ✅ 可以 |
| `WHERE` | ❌ 標準 SQL 不行（SQLite 可以，但不要依賴） |
| `GROUP BY` / `HAVING` | ❌ 標準 SQL 不行（MySQL、SQLite 可以） |

原因跟 SQL 的**執行順序**有關：WHERE 比 SELECT 先執行，那時候別名還不存在。
2-4 課會詳細說明。

實際比較三種寫法（都在 SQLite 執行）：

```sql
-- ① ORDER BY 用別名：標準 SQL 允許
SELECT question_id, score * 2 AS double_score FROM questions
ORDER BY double_score DESC LIMIT 3;

-- ② WHERE 用別名：SQLite 能跑，但不符合標準
SELECT question_id, score * 2 AS double_score FROM questions
WHERE double_score > 4;

-- ③ WHERE 改寫原本的算式：標準寫法，各家都能跑
SELECT question_id, score * 2 AS double_score FROM questions
WHERE score * 2 > 4;
```

三句的結果都一樣：

| question_id | double_score |
|---|---|
| 4 | 5.0 |
| 5 | 5.0 |
| 6 | 5.0 |

- ①：配分最高的是第 4～6 題（2.5 分，乘 2 是 5.0）
- ②：在 SQL Server、PostgreSQL、Oracle 執行會出錯（找不到 double_score 欄位）；SQLite 會幫你換回原本的算式，所以剛好能跑
- ③：WHERE 寫原本的算式 `score * 2`，換到哪一家資料庫都能執行。**要篩選計算結果，用這種寫法**

## 💼 工作小技巧

- 用 `DISTINCT` 快速了解某個欄位有哪些值：`SELECT DISTINCT status FROM orders;`
- 如果你發現自己常常需要加 `DISTINCT` 才能讓結果正確，通常代表 JOIN 寫錯了，
  導致資料重複。先檢查 JOIN 條件，不要用 DISTINCT 硬蓋過去
- 報表給非技術人員看時，用中文別名會更友善

## 小測驗

1. 關於 SQL 的 SELECT 與關聯代數的投影，下列敘述何者正確？
   (A) 兩者都會自動去除重複
   (B) 兩者都不會去除重複
   (C) 投影會去除重複，SELECT 預設不會
   (D) SELECT 會去除重複，投影不會

2. `SELECT DISTINCT year, subject FROM exams;` 的作用是？
   (A) 只對 year 去重複
   (B) 只對 subject 去重複
   (C) 對 year 和 subject 的組合去重複
   (D) 語法錯誤

3. 在 SQLite 中，`SELECT 'subject' FROM exams;` 的結果是？
   (A) 每份考試的科目名稱
   (B) 每一列都顯示 subject 這個字
   (C) 欄位名稱改成 subject
   (D) 語法錯誤

4. 下列哪一個寫法，能把結果欄位命名為「考試 科目」？
   (A) `SELECT subject AS 考試 科目 FROM exams;`
   (B) `SELECT subject AS '考試 科目' FROM exams;`
   (C) `SELECT subject AS "考試 科目" FROM exams;`
   (D) `SELECT "subject" = 考試 科目 FROM exams;`

<details>
<summary>看答案</summary>

1. **(C)**
2. **(C)**
3. **(B)** 單引號是文字資料，每一列都會顯示同一段文字「subject」
4. **(C)** 名稱用雙引號。(A) 有空白沒加引號，語法錯誤；(B) 在 SQLite、MySQL 可以執行，但單引號代表文字，不是標準寫法
</details>
