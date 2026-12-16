# 4-2 IN / EXISTS / ANY / ALL 🎯

這四個都用來搭配「多列子查詢」。

## 先看一個簡單例子：哪些社團有人參加

用 3-2 課的學生和社團表（建表 SQL 見 3-2 課）：

**my_students（學生）**

| sid | name | club_id |
|---|---|---|
| 1 | 小明 | 1 |
| 2 | 小華 | 1 |
| 3 | 小美 | 2 |
| 4 | 阿強 | **NULL**（沒參加社團） |

**my_clubs（社團）**

| club_id | club_name |
|---|---|
| 1 | 程式社 |
| 2 | 攝影社 |
| 3 | 熱舞社 |

用眼睛看就知道答案：程式社、攝影社**有人**參加，熱舞社**沒人**參加。下面看各種寫法算出來的結果是不是這樣。

### IN：有人參加的社團

```sql
SELECT club_name FROM my_clubs
WHERE club_id IN (SELECT club_id FROM my_students);
```

子查詢回傳學生的 club_id 清單：1、1、2、NULL。社團編號在清單裡的就留下：

| club_name |
|---|
| 程式社 |
| 攝影社 |

✅ 正確。

### NOT IN：沒人參加的社團（⚠️ 陷阱）

```sql
SELECT club_name FROM my_clubs
WHERE club_id NOT IN (SELECT club_id FROM my_students);
```

結果：**0 列**！熱舞社明明沒人參加，卻沒有查出來。

原因是清單裡有阿強的 **NULL**。以熱舞社（club_id = 3）為例：

```
3 NOT IN (1, 1, 2, NULL)
= 3 <> 1 AND 3 <> 1 AND 3 <> 2 AND 3 <> NULL
= TRUE   AND TRUE   AND TRUE   AND UNKNOWN
= UNKNOWN          ← WHERE 只留 TRUE，所以熱舞社被丟掉
```

「3 和 NULL（不知道的值）不相等嗎？」答案是「不知道」，整個條件就變成不知道（1-6 課的三值邏輯）。

### 兩種正確寫法

```sql
-- 解法 1：子查詢排除 NULL
SELECT club_name FROM my_clubs
WHERE club_id NOT IN (SELECT club_id FROM my_students WHERE club_id IS NOT NULL);

-- 解法 2：改用 NOT EXISTS
SELECT club_name FROM my_clubs c
WHERE NOT EXISTS (SELECT 1 FROM my_students s WHERE s.club_id = c.club_id);
```

兩句的結果都是：

| club_name |
|---|
| 熱舞社 |

### NOT EXISTS 怎麼運作：一步一步看

先不管語法，想成你手上有社團和學生兩張名單，要用手工找出「沒有人參加的社團」。你會這樣做：拿起一個社團，翻一遍學生名單，問自己「**有沒有**學生是這個社的？」

- 程式社（1）：翻名單，有，小明是 → **有人**，不是答案
- 攝影社（2）：翻名單，有，小美是 → **有人**，不是答案
- 熱舞社（3）：從頭翻到尾，一個都沒有 → **沒有人**，是答案 ✅

`NOT EXISTS` 做的就是這件事。對照到 SQL：

```sql
SELECT club_name FROM my_clubs c          -- 一個一個拿起社團（c 是 my_clubs 的別名）
WHERE NOT EXISTS (                        -- 問：是不是「沒有」……
    SELECT 1 FROM my_students s           --   翻學生名單（s 是 my_students 的別名）
    WHERE s.club_id = c.club_id           --   找這個社團的學生
);
```

**1. 外層的每個社團都會跑一次子查詢**

子查詢裡用到外層的 `c.club_id`，這種寫法叫**相關子查詢**（4-3 課）。每處理一個社團，就把它的編號代進子查詢跑一次：

```
輪到程式社 → SELECT 1 FROM my_students s WHERE s.club_id = 1   → 找到 2 列
輪到攝影社 → SELECT 1 FROM my_students s WHERE s.club_id = 2   → 找到 1 列
輪到熱舞社 → SELECT 1 FROM my_students s WHERE s.club_id = 3   → 找到 0 列
```

**2. EXISTS 只看「有沒有找到」**

括號裡是「去找這個社團的學生」，前面的 `EXISTS`／`NOT EXISTS` 只看找到幾列，不看內容：

| 括號裡找到的學生 | `EXISTS`（有嗎？） | `NOT EXISTS`（沒有嗎？） |
|---|---|---|
| 1 列以上 | TRUE | FALSE |
| 0 列 | FALSE | **TRUE** |

`WHERE` 只留下 TRUE 的社團。套到三個社團：

| 社團 | 子查詢：找 club_id 相同的學生 | 找到幾人 | `NOT EXISTS` |
|---|---|---|---|
| 程式社（1） | 小明、小華 | 2 | FALSE，排除 |
| 攝影社（2） | 小美 | 1 | FALSE，排除 |
| 熱舞社（3） | 沒有 | 0 | **TRUE，留下** |

所以整句的白話是：列出社團名稱，條件是**找不到任何一個學生**的 club_id 等於這個社團的 club_id，也就是「沒有人參加的社團」。

**3. `SELECT 1` 是什麼？**

`SELECT 1` 的意思是「每找到一列，就輸出一個常數 1」，不取任何欄位。例如輪到程式社時，子查詢找到小明、小華兩列，結果就是兩列的 1。

因為 `EXISTS` 只在乎找到幾列，完全不看選了什麼欄位，所以下面三種寫法結果都一樣：

```sql
WHERE NOT EXISTS (SELECT 1      FROM my_students s WHERE s.club_id = c.club_id)
WHERE NOT EXISTS (SELECT *      FROM my_students s WHERE s.club_id = c.club_id)
WHERE NOT EXISTS (SELECT s.name FROM my_students s WHERE s.club_id = c.club_id)
```

💼 寫 `SELECT 1` 是業界習慣，等於告訴讀程式的人「我只是確認資料存不存在，欄位不重要」。資料庫遇到 `EXISTS` 也不會真的去讀欄位，三種寫法的效能基本上一樣。

**4. 看得懂程式的話，它相當於兩層迴圈**

```
for 每個社團 c in 社團名單:
    找到 = false
    for 每個學生 s in 學生名單:
        if s.club_id == c.club_id:
            找到 = true
            break                 ← 找到第一個就停，不用翻完
    if not 找到:                  ← 這就是 NOT EXISTS
        印出 c.club_name
```

**5. 為什麼 NOT EXISTS 不怕 NULL**

阿強的 NULL 在比對 `s.club_id = c.club_id` 時結果是 UNKNOWN，那一列不算「找到」而已，不會讓整個條件變成 UNKNOWN。`EXISTS` 只會回傳 TRUE 或 FALSE，所以 NOT EXISTS 不受影響。

### EXISTS：有人參加的社團

```sql
SELECT club_name FROM my_clubs c
WHERE EXISTS (SELECT 1 FROM my_students s WHERE s.club_id = c.club_id);
```

| club_name |
|---|
| 程式社 |
| 攝影社 |

和 IN 的結果一樣。程式社有兩個學生，但 EXISTS 只看「有沒有」，社團只出現一次。

### 整理

| 寫法 | 結果 | 對不對 |
|---|---|---|
| `IN (子查詢)` | 程式社、攝影社 | ✅ |
| `EXISTS (子查詢)` | 程式社、攝影社 | ✅ |
| `NOT IN (子查詢)` | **0 列** | ❌ 子查詢有 NULL |
| `NOT IN (子查詢 … IS NOT NULL)` | 熱舞社 | ✅ |
| `NOT EXISTS (子查詢)` | 熱舞社 | ✅ |
| 3-3 課的 `LEFT JOIN … WHERE s.sid IS NULL` | 熱舞社 | ✅ |

💼 **工作建議**：要寫「不存在」的條件時，優先用 **NOT EXISTS** 或 **LEFT JOIN + IS NULL**，避開 NOT IN 的陷阱。

接下來用題庫做一次，觀念完全相同。

## IN / NOT IN

```sql
WHERE question_id IN (SELECT question_id FROM practice_log)       -- 在清單中
WHERE question_id NOT IN (SELECT question_id FROM practice_log)   -- 不在清單中
```

用 `SELECT ... FROM questions WHERE ...` 實際跑（子查詢的清單是 1、2、4、8、8、13、14、16、19、22）：

| 寫法 | 結果 |
|---|---|
| `IN` | 9 題：1、2、4、8、13、14、16、19、22 |
| `NOT IN` | 21 題：其餘沒作答過的題目 |

9 ＋ 21 ＝ 30，剛好互補。這是因為清單裡**沒有 NULL**；有 NULL 時就不互補了，見下一節。

### ⚠️ NOT IN 的 NULL 陷阱（重要！）

**子查詢的結果只要有一個 NULL，NOT IN 就會回傳空的結果。**

```sql
-- 想找「答案不在第 5 份考試答案中」的題目
-- 第 5 份考試的答案是 C、B、A、NULL、A
SELECT * FROM questions
WHERE answer NOT IN (SELECT answer FROM questions WHERE exam_id = 5);
-- 結果：0 筆！
```

原因（用 1-6 課的三值邏輯）：
```
answer NOT IN ('C', 'B', 'A', NULL)
= answer <> 'C' AND answer <> 'B' AND answer <> 'A' AND answer <> NULL
                                                         ↑ 永遠是 UNKNOWN
= ... AND UNKNOWN
= 最好的情況也只是 UNKNOWN，永遠不會是 TRUE
```

輸入資料：第 5 份考試的答案

| question_id | answer |
|---|---|
| 26 | C |
| 27 | B |
| 28 | A |
| 29 | **NULL** |
| 30 | A |

**解法**：
1. 子查詢加上 `WHERE 欄位 IS NOT NULL`
2. 改用 `NOT EXISTS`（不受 NULL 影響）

三種寫法實際跑的結果（只列 question_id、answer）：

| 寫法 | 結果 |
|---|---|
| ❌ `WHERE answer NOT IN (SELECT answer FROM questions WHERE exam_id = 5)` | **0 筆** |
| ✅ 解法 1：`... NOT IN (SELECT answer FROM questions WHERE exam_id = 5 AND answer IS NOT NULL)` | 1 筆：第 24 題（D） |
| ✅ 解法 2：`WHERE NOT EXISTS (SELECT 1 FROM questions x WHERE x.exam_id = 5 AND x.answer = q.answer)` | 2 筆：第 24 題（D）、第 29 題（NULL） |

- 第 5 份考試的答案有 A、B、C，所以只有答案是 D 的第 24 題「不在清單中」
- ⚠️ 兩種解法差一筆：**外層**的第 29 題 answer 也是 NULL。
  - 解法 1：`NULL NOT IN ('C', 'B', 'A')` 是 UNKNOWN，被排除
  - 解法 2：子查詢找不到 `x.answer = NULL` 的列，`NOT EXISTS` 成立，所以第 29 題被留下
  - 要排除第 29 題，解法 2 外層再加 `AND q.answer IS NOT NULL`。寫「不存在」條件時，外層欄位有 NULL 的情況也要想清楚

## EXISTS / NOT EXISTS

`EXISTS` 只檢查**子查詢有沒有回傳任何一列**，不在乎回傳什麼值。

```sql
-- 作答過的題目
SELECT * FROM questions q
WHERE EXISTS (SELECT 1 FROM practice_log p WHERE p.question_id = q.question_id);
```

- 子查詢裡寫 `SELECT 1`、`SELECT *` 都可以，因為只看「有沒有」
- 子查詢用到了外層的 `q.question_id`，這叫**相關子查詢**（下一課）
- 找到第一筆就停止，不用把全部結果找完

結果：9 題，和 `IN` 寫法完全相同（第 1、2、4、8、13、14、16、19、22 題）。逐題看幾個例子：

| q.question_id | 子查詢 `SELECT 1 FROM practice_log WHERE question_id = ?` 找到幾列 | EXISTS |
|---|---|---|
| 1 | 1 列 | TRUE，留下 |
| 3 | 0 列 | FALSE，排除 |
| 8 | 2 列（找到第一列就停） | TRUE，留下（只出現一次） |

### IN vs EXISTS

| | IN | EXISTS |
|---|---|---|
| 判斷方式 | 值是否在清單中 | 子查詢是否有結果 |
| NULL 問題 | `NOT IN` 遇到 NULL 會出錯 | **不受影響** |
| 子查詢 | 通常是獨立的 | 通常是相關子查詢 |

💼 **工作建議**：要寫「不存在」的條件時，優先用 **`NOT EXISTS`** 或 **LEFT JOIN + IS NULL**，避開 NOT IN 的陷阱。

## ANY / ALL 🎯

> ⚠️ **SQLite 不支援 ANY / ALL**，本節只看講義，練習檔用等價寫法。
> MySQL、SQL Server、PostgreSQL、Oracle 都支援。

| 寫法 | 意思 | 等價寫法 |
|---|---|---|
| `x > ANY (子查詢)` | 比**其中任何一個**大就成立 | `x > (SELECT MIN(...))` |
| `x > ALL (子查詢)` | 比**全部**都大才成立 | `x > (SELECT MAX(...))` |
| `x < ANY (子查詢)` | 比其中任何一個小 | `x < (SELECT MAX(...))` |
| `x < ALL (子查詢)` | 比全部都小 | `x < (SELECT MIN(...))` |
| `x = ANY (子查詢)` | 等於其中一個 | **等於 `x IN (子查詢)`** |
| `x <> ALL (子查詢)` | 跟全部都不相等 | **等於 `x NOT IN (子查詢)`** |

`SOME` 和 `ANY` 意思完全一樣。

🎯 **ANY／ALL 只能接子查詢**：標準 SQL 的語法是 `x 比較運算子 ANY (子查詢)`，不能直接接一串值，`x > ANY (10, 20, 30)` 在標準 SQL 裡不合法。考試一律照這個寫。

💼 **真實 DBMS 的差異**：只有少數資料庫有自己的擴充，不能拿到別的資料庫用：

| DBMS | 接子查詢 | 接值清單 `(10, 20, 30)` | 其他寫法 |
|---|---|---|---|
| Oracle | ✅ | ✅ 例如 `sal > ANY (1000, 2000)` | |
| PostgreSQL | ✅ | ❌ | 可以接**陣列**：`x = ANY (ARRAY[1, 2, 3])` |
| SQL Server、MySQL | ✅ | ❌ | |
| SQLite | ❌ 完全不支援 | ❌ | 用上表的等價寫法 |

要和一串固定的值比較時，直接用更簡單的寫法：`x = ANY (1, 2, 3)` 寫成 `x IN (1, 2, 3)`；`x > ANY (10, 20, 30)` 就是比最小的大，寫成 `x > 10`；`x > ALL (10, 20, 30)` 就是比最大的大，寫成 `x > 30`。

💡 **記法**：子查詢結果是 {2, 5, 8}
- `x > ANY` → 只要 > 2（最小的）就成立
- `x > ALL` → 必須 > 8（最大的）才成立

```sql
-- 薪水比「所有」業務部員工都高的人
SELECT * FROM emp
WHERE salary > ALL (SELECT salary FROM emp WHERE dept = '業務部');
```

`emp` 不在題庫裡，用下面 5 筆資料示範：

| name | dept | salary |
|---|---|---|
| 王小明 | 業務部 | 40000 |
| 李小華 | 業務部 | 50000 |
| 陳大文 | 工程部 | 45000 |
| 林志強 | 工程部 | 60000 |
| 張美玲 | 人資部 | 52000 |

子查詢（業務部的薪水）回傳 {40000, 50000}。SQLite 不支援 ALL／ANY，結果是用等價寫法 `salary > (SELECT MAX(salary) ...)`、`salary > (SELECT MIN(salary) ...)` 在 SQLite 實際跑出來的：

| name | salary | `> ALL`（要 > 50000） | `> ANY`（只要 > 40000） |
|---|---|---|---|
| 王小明 | 40000 | | |
| 李小華 | 50000 | | ✅ |
| 陳大文 | 45000 | | ✅ |
| 林志強 | 60000 | ✅ | ✅ |
| 張美玲 | 52000 | ✅ | ✅ |
| **筆數** | | **2** | **4** |

- `> ALL`：要比業務部**最高**的 50000 還高，只有林志強、張美玲
- `> ANY`：只要比業務部**最低**的 40000 高就成立，連業務部的李小華也算（50000 > 40000）

## 小測驗

1. 子查詢回傳 {10, 20, 30}，下列條件何者成立時 x 一定大於 30？
   (A) x > ANY (B) x > ALL (C) x = ANY (D) x < ALL

2. 下列哪一個寫法與 `x IN (子查詢)` 等價？
   (A) x = ALL (B) x = ANY (C) x <> ANY (D) x > ANY

3. 子查詢結果為 {1, 2, NULL}，則 `3 NOT IN (子查詢)` 的結果為？
   (A) TRUE (B) FALSE (C) UNKNOWN (D) 錯誤

<details>
<summary>看答案</summary>

1. **(B)**
2. **(B)**
3. **(C)**。3 <> 1 為 TRUE，3 <> 2 為 TRUE，3 <> NULL 為 UNKNOWN；TRUE AND TRUE AND UNKNOWN = UNKNOWN
</details>
