# 4-4 CASE WHEN 條件運算 💼

## 觀念

`CASE WHEN` 是 SQL 的「**如果…就…否則…**」，可以依條件產生不同的值。
類似 Excel 的 `IF()` 函數。

## 先看一個簡單例子：把分數換成等第

用 2-1 課的 6 人成績表 `my_scores`（建表 SQL 見 2-1 課）。規則：85 分以上「優」、70 分以上「良」、60 分以上「及格」、沒有成績「缺考」。

```sql
SELECT name, score,
       CASE
           WHEN score IS NULL THEN '缺考'
           WHEN score >= 85   THEN '優'
           WHEN score >= 70   THEN '良'
           WHEN score >= 60   THEN '及格'
           ELSE '不及格'
       END AS 等第
FROM my_scores;
```

每個人**從第一個 WHEN 開始往下檢查，碰到第一個成立的就停**：

| name | score | 檢查過程 | 等第 |
|---|---|---|---|
| 小明 | 80 | IS NULL 否 → >= 85 否 → **>= 70 是**，停 | 良 |
| 小華 | 90 | IS NULL 否 → **>= 85 是**，停 | 優 |
| 小美 | NULL | **IS NULL 是**，停 | 缺考 |
| 阿強 | 70 | IS NULL 否 → >= 85 否 → **>= 70 是**，停 | 良 |
| 阿傑 | 60 | IS NULL 否 → >= 85 否 → >= 70 否 → **>= 60 是**，停 | 及格 |
| 阿美 | 90 | IS NULL 否 → **>= 85 是**，停 | 優 |

90 分的小華也符合 `>= 70`、`>= 60`，但檢查到 `>= 85` 成立就停了，所以是「優」。

### ⚠️ 陷阱 1：WHEN 的順序寫反

把順序改成從寬鬆到嚴格（`>= 60` 寫在最前面）：

```sql
CASE WHEN score >= 60 THEN '及格'
     WHEN score >= 70 THEN '良'
     WHEN score >= 85 THEN '優'
END
```

| name | score | 正確順序 | 順序寫反 |
|---|---|---|---|
| 小明 | 80 | 良 | **及格** |
| 小華 | 90 | 優 | **及格** |
| 小美 | NULL | 缺考 | NULL |
| 阿強 | 70 | 良 | **及格** |
| 阿傑 | 60 | 及格 | 及格 |
| 阿美 | 90 | 優 | **及格** |

有成績的人全部變成「及格」：每個人的第一個 WHEN `>= 60` 就成立，後面的條件根本沒機會檢查。**範圍條件要從嚴格寫到寬鬆。**

### ⚠️ 陷阱 2：沒寫 ELSE，也沒處理 NULL

上面「順序寫反」的版本沒有 `WHEN score IS NULL`，也沒有 ELSE。小美的 NULL 和每個條件比較都是 UNKNOWN，沒有任何 WHEN 成立，結果就是 **NULL**，而不是「缺考」。

### 放在彙總函數裡：每班各有幾人

```sql
SELECT class,
       COUNT(*) AS 人數,
       SUM(CASE WHEN score >= 70 THEN 1 ELSE 0 END)     AS 七十分以上,
       SUM(CASE WHEN score IS NULL THEN 1 ELSE 0 END)   AS 缺考
FROM my_scores
GROUP BY class;
```

| class | 人數 | 七十分以上 | 缺考 |
|---|---|---|---|
| A班 | 3 | 2 | 1 |
| B班 | 2 | 1 | 0 |
| C班 | 1 | 1 | 0 |

每個人先依條件換成 1 或 0，再用 SUM 加起來，就是「符合條件的人數」。A班：小明 1 ＋ 小華 1 ＋ 小美 0 ＝ 2 人七十分以上；缺考欄則是小美 1 ＋ 其他 0 ＝ 1。

### 整理

| 重點 | 例子 |
|---|---|
| 由上往下檢查，第一個成立就停 | 90 分在 `>= 85` 就停，是「優」 |
| 範圍條件從嚴格寫到寬鬆 | `>= 60` 寫在最前面，全部變「及格」 |
| 沒有任何 WHEN 成立、又沒寫 ELSE，結果是 NULL | 小美在沒處理 NULL 的版本是 NULL |
| `SUM(CASE WHEN 條件 THEN 1 ELSE 0 END)` | 計算符合條件的人數 |

接下來用題庫做一次。

## 兩種寫法

### 1. 搜尋式 CASE（最常用）

```sql
CASE
    WHEN 條件1 THEN 結果1
    WHEN 條件2 THEN 結果2
    ELSE 其他結果
END
```

```sql
SELECT question_id, score,
       CASE
           WHEN score >= 2.5 THEN '高配分'
           WHEN score >= 2   THEN '一般'
           ELSE '低配分'
       END AS 配分等級
FROM questions;
```

結果（30 列，每種配分各舉一題）：

| question_id | score | 配分等級 | 判斷過程 |
|---|---|---|---|
| 1 | 1.5 | 低配分 | `>= 2.5` 否 → `>= 2` 否 → 走 ELSE |
| 4 | 2.5 | 高配分 | `>= 2.5` 是，停止 |
| 7 | 2.0 | 一般 | `>= 2.5` 否 → `>= 2` 是，停止 |

全部 30 題的分布：高配分 3 題、一般 24 題、低配分 3 題。

### 2. 簡單式 CASE（比對單一欄位的值）

```sql
CASE 欄位
    WHEN 值1 THEN 結果1
    WHEN 值2 THEN 結果2
    ELSE 其他結果
END
```

```sql
SELECT log_id,
       CASE is_correct WHEN 1 THEN '✔ 答對' WHEN 0 THEN '✘ 答錯' END AS 結果
FROM practice_log;
```

結果（共 10 列，列前 3 列）：

| log_id | 結果 |
|---|---|
| 1 | ✔ 答對 |
| 2 | ✘ 答錯 |
| 3 | ✔ 答對 |

資料表裡存的是 1、0，顯示時換成看得懂的文字。

## 規則

- 由上往下判斷，**第一個成立的 WHEN 就停止**，所以範圍條件要從嚴格到寬鬆排
- 沒有任何 WHEN 成立、又沒寫 ELSE 時，結果是 **NULL**
- 最後一定要寫 `END`
- 每個 THEN 的結果型態最好一致（都是文字或都是數字）
- ⚠️ 簡單式 CASE 無法判斷 NULL（`CASE x WHEN NULL` 永遠不成立），要用搜尋式 `WHEN x IS NULL`

  實際比較（第 29 題的 answer 是 NULL）：

  ```sql
  SELECT question_id, answer,
         CASE answer WHEN NULL THEN '未輸入' ELSE '有答案' END AS 簡單式,
         CASE WHEN answer IS NULL THEN '未輸入' ELSE '有答案' END AS 搜尋式
  FROM questions WHERE question_id IN (28, 29);
  ```

  | question_id | answer | 簡單式 | 搜尋式 |
  |---|---|---|---|
  | 28 | A | 有答案 | 有答案 |
  | 29 | NULL | **有答案** ❌ | 未輸入 ✅ |

  簡單式其實是在比 `answer = NULL`，結果是 UNKNOWN，不算成立，所以走到 ELSE

## 💼 CASE 可以放在任何地方

### 放在 SELECT：轉換顯示

把代碼轉成看得懂的文字（工作上超常用）：`1 → 男`、`'P' → 處理中`

### 放在 ORDER BY：自訂排序

```sql
ORDER BY CASE subject WHEN '網路概論' THEN 1 WHEN '計算機原理' THEN 2 END
```

`SELECT exam_id, year, subject FROM exams ORDER BY ...` 的結果：

| exam_id | year | subject | CASE 算出的排序值 |
|---|---|---|---|
| 3 | 112 | 網路概論 | 1 |
| 5 | 113 | 網路概論 | 1 |
| 1 | 110 | 計算機原理 | 2 |
| 2 | 111 | 計算機原理 | 2 |
| 4 | 113 | 計算機原理 | 2 |

不照字元編碼，而是照自己指定的順序：網路概論排在前面。（排序值相同的列之間，順序沒有保證，要固定可以再加 `, year`。）

### ⭐ 放在彙總函數裡：條件計數（樞紐分析）

這是 CASE 最強大的用法，把「列」轉成「欄」：

```sql
SELECT exam_id,
       SUM(CASE WHEN answer = 'A' THEN 1 ELSE 0 END) AS A的題數,
       SUM(CASE WHEN answer = 'B' THEN 1 ELSE 0 END) AS B的題數,
       SUM(CASE WHEN answer = 'C' THEN 1 ELSE 0 END) AS C的題數,
       SUM(CASE WHEN answer = 'D' THEN 1 ELSE 0 END) AS D的題數
FROM questions
GROUP BY exam_id;
```

| exam_id | A的題數 | B的題數 | C的題數 | D的題數 |
|---|---|---|---|---|
| 1 | 0 | 3 | 3 | 0 |
| 2 | 2 | 4 | 1 | 0 |
| 3 | 1 | 2 | 3 | 0 |
| 4 | 3 | 0 | 2 | 1 |
| 5 | 2 | 1 | 1 | 0 |

一次查詢就得到一張樞紐分析表，不用分成好幾次查。

怎麼算出來的：以 exam 5 為例，5 題的答案是 C、B、A、NULL、A

| question_id | answer | A的 CASE | B的 CASE | C的 CASE | D的 CASE |
|---|---|---|---|---|---|
| 26 | C | 0 | 0 | 1 | 0 |
| 27 | B | 0 | 1 | 0 | 0 |
| 28 | A | 1 | 0 | 0 | 0 |
| 29 | NULL | 0 | 0 | 0 | 0 |
| 30 | A | 1 | 0 | 0 | 0 |
| **SUM** | | **2** | **1** | **1** | **0** |

每一列在每一欄只會得到 1 或 0，SUM 加起來就是個數。exam 5 四欄加起來是 4，不是 5：第 29 題答案是 NULL，四個 WHEN 都不成立，全部走 ELSE 0。

### 放在 UPDATE：依條件更新不同的值（第 5 單元）

```sql
UPDATE questions SET score = CASE WHEN exam_id = 1 THEN 2 ELSE score END;
```

（在題庫複本的 `my_` 練習表上執行驗證，不要直接改題庫。）

| | exam 1 的 6 題 | 其他 24 題 |
|---|---|---|
| 執行前 | 1.5、1.5、1.5、2.5、2.5、2.5 | 全部 2.0 |
| 執行後 | **全部 2.0** | 全部 2.0（`ELSE score`：設回原本的值） |

⚠️ 執行後顯示「影響 30 列」，不是 6 列：沒有 WHERE，每一列都被 UPDATE 了一次，只是其他 24 列被設回原值。只想改 exam 1 時，比較好的寫法是 `UPDATE ... SET score = 2 WHERE exam_id = 1;`（影響 6 列）。

## 小測驗

1. 下列 SQL 中，score = 2.5 的題目會得到什麼結果？
   ```sql
   CASE WHEN score >= 2 THEN '一般' WHEN score >= 2.5 THEN '高' ELSE '低' END
   ```
   (A) 一般 (B) 高 (C) 低 (D) NULL

<details>
<summary>看答案</summary>

**(A)**。第一個 WHEN（score >= 2）就成立了，不會再往下判斷。正確寫法要把 `>= 2.5` 放前面。
</details>
