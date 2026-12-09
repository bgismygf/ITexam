# 4-5 CTE（WITH 子句） 💼

## 觀念

**CTE（Common Table Expression，通用資料表運算式）** 用 `WITH` 先替子查詢**取一個名字**，
後面的主查詢就可以像使用資料表一樣使用它。

```sql
WITH 名稱 AS (
    子查詢
)
SELECT ... FROM 名稱;
```

## 為什麼要用 CTE：可讀性

同一個需求，子查詢寫法 vs CTE 寫法：

```sql
-- 子查詢：要從裡面往外讀
SELECT AVG(題數) FROM (
    SELECT exam_id, COUNT(*) AS 題數 FROM questions GROUP BY exam_id
) AS t;

-- CTE：由上往下讀，像寫步驟
WITH exam_counts AS (
    SELECT exam_id, COUNT(*) AS 題數 FROM questions GROUP BY exam_id
)
SELECT AVG(題數) FROM exam_counts;
```

兩種寫法的結果相同，都是 **6.0**（4-1 課算過：每份考試題數 6、7、6、6、5，平均 6.0）。CTE 只是換一種寫法，不會改變結果。

## 多個 CTE

用逗號分隔，後面的 CTE 可以使用前面的：

```sql
WITH
step1 AS (SELECT ...),
step2 AS (SELECT ... FROM step1),
step3 AS (SELECT ... FROM step2)
SELECT * FROM step3;
```

複雜的報表 SQL 用這種方式，可以把問題拆成一步一步，每一步都能單獨檢查。

實際例子：用 2-1 課的 6 人成績表 `my_scores`，列出「班平均 80 分以上的班級的**所有學生**」：

```sql
WITH
class_avg AS (                                   -- 第 1 步：算每班平均
    SELECT class, AVG(score) AS 班平均 FROM my_scores GROUP BY class
),
good_class AS (                                  -- 第 2 步：用第 1 步的結果，挑出平均 >= 80 的班
    SELECT class FROM class_avg WHERE 班平均 >= 80
)
SELECT s.name, s.class, s.score                  -- 第 3 步：列出這些班的學生
FROM my_scores s
JOIN good_class g ON s.class = g.class;
```

每一步的結果：

| 步驟 | 內容 |
|---|---|
| class_avg | A班 85、B班 65、C班 90 |
| good_class | A班、C班（B班 65 被排除） |
| 主查詢 | 把學生和 good_class JOIN，只留下 A班、C班的學生 |

最後結果：

| name | class | score |
|---|---|---|
| 小明 | A班 | 80 |
| 小華 | A班 | 90 |
| 小美 | A班 | NULL |
| 阿美 | C班 | 90 |

💡 除錯技巧：結果不對時，把主查詢暫時改成 `SELECT * FROM class_avg;` 或 `SELECT * FROM good_class;`，就能一步一步檢查是哪一步出錯。

## CTE 可以重複使用

同一個 CTE 在主查詢裡可以用好幾次（子查詢則要重寫好幾遍）：

```sql
WITH stats AS (SELECT exam_id, COUNT(*) AS cnt FROM questions GROUP BY exam_id)
SELECT * FROM stats
WHERE cnt = (SELECT MAX(cnt) FROM stats);
```

執行過程：

| 步驟 | 結果 |
|---|---|
| stats | exam 1～5 的題數：6、7、6、6、5 |
| 子查詢 `SELECT MAX(cnt) FROM stats`（第 1 次使用 stats） | 7 |
| 主查詢 `SELECT * FROM stats WHERE cnt = 7`（第 2 次使用 stats） | 見下表 |

結果：

| exam_id | cnt |
|---|---|
| 2 | 7 |

## 遞迴 CTE（進階）

`WITH RECURSIVE` 可以讓 CTE **參照自己**，用來處理：
- 階層資料：組織架構、分類樹、留言串（3-5 課的延伸）
- 產生數列：1 到 100、每一天的日期

```sql
WITH RECURSIVE nums(n) AS (
    SELECT 1                           -- 起點（錨點）
    UNION ALL
    SELECT n + 1 FROM nums WHERE n < 10   -- 遞迴部分 + 停止條件
)
SELECT n FROM nums;   -- 1, 2, 3, ..., 10
```

結構：
1. **錨點成員**：第一批資料
2. `UNION ALL`
3. **遞迴成員**：用上一輪的結果產生下一輪
4. 某一輪沒有產生新資料時停止

上面 nums 的執行過程：

| 輪次 | 用上一輪的哪個值 | 產生的資料 |
|---|---|---|
| 錨點 | — | 1 |
| 第 1 輪 | 1（1 < 10 成立） | 2 |
| 第 2 輪 | 2 | 3 |
| … | … | … |
| 第 9 輪 | 9（9 < 10 成立） | 10 |
| 第 10 輪 | 10（10 < 10 **不成立**） | 沒有新資料 → 停止 |

結果：10 列，n ＝ 1、2、3、…、10。

⚠️ 一定要有停止條件，否則會無限迴圈。

> 💼 SQL Server 寫 `WITH` 就好，不用寫 `RECURSIVE`；MySQL 8.0 以上、PostgreSQL、SQLite 要寫 `WITH RECURSIVE`。

## 💼 工作小技巧

- 寫複雜查詢時，先用 CTE 一步一步拆解，每完成一步就 `SELECT * FROM 該步驟` 檢查
- CTE 只在**這一句 SQL** 有效，執行完就消失。要長期重複使用，請建立 **View**（第 9-1 課）
