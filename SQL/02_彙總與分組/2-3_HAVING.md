# 2-3 HAVING 與 WHERE 的差別 🎯

## 觀念

`HAVING` 用來**篩選分組後的結果**。

## 先看一個簡單例子：哪些班級符合條件

繼續用 6 人成績表 `my_scores`（建表 SQL 見 2-1 課）。2-2 課分組後的結果是：

| class | 組裡的人 | 人數 | 平均 |
|---|---|---|---|
| A班 | 小明 80、小華 90、小美 NULL | 3 | 85.0 |
| B班 | 阿強 70、阿傑 60 | 2 | 65.0 |
| C班 | 阿美 90 | 1 | 90.0 |

### HAVING：篩選「組」

```sql
-- 人數 2 人以上的班級
SELECT class, COUNT(*) AS 人數
FROM my_scores
GROUP BY class
HAVING COUNT(*) >= 2;
```

| class | 人數 |
|---|---|
| A班 | 3 |
| B班 | 2 |

C班只有 1 人，**整組**被丟掉。

```sql
-- 平均 80 分以上的班級
SELECT class, AVG(score) AS 平均
FROM my_scores
GROUP BY class
HAVING AVG(score) >= 80;
```

| class | 平均 |
|---|---|
| A班 | 85.0 |
| C班 | 90.0 |

B班平均 65，被丟掉。

### WHERE：篩選「列」

```sql
-- 每班 70 分以上的有幾人
SELECT class, COUNT(*) AS 人數
FROM my_scores
WHERE score >= 70
GROUP BY class;
```

| class | 原本的人 | WHERE 之後剩下 | 人數 |
|---|---|---|---|
| A班 | 小明 80、小華 90、小美 NULL | 小明、小華（NULL >= 70 不成立） | 2 |
| B班 | 阿強 70、阿傑 60 | 阿強 | 1 |
| C班 | 阿美 90 | 阿美 | 1 |

WHERE 一次看**一個學生**，把不到 70 分的人先拿掉，再分組計算。

### 兩個一起用

```sql
-- 70 分以上的人數達 2 人的班級
SELECT class, COUNT(*) AS 人數
FROM my_scores
WHERE score >= 70            -- ① 先拿掉不到 70 分的學生（篩列）
GROUP BY class               -- ② 分組：A班 2 人、B班 1 人、C班 1 人
HAVING COUNT(*) >= 2;        -- ③ 留下人數 >= 2 的組（篩組）
```

| class | 人數 |
|---|---|
| A班 | 2 |

### 寫錯地方會怎樣

| 寫法 | 結果 | 原因 |
|---|---|---|
| `WHERE COUNT(*) >= 2` | ❌ 錯誤 `misuse of aggregate: COUNT()` | WHERE 執行時還沒分組，一次只看一個學生，「一個學生的人數」沒有意義 |
| `HAVING class = 'A班'` | ✅ A班 3 人 | 能跑，但應該寫在 WHERE（先篩掉 B、C 班的學生，就不用替它們分組計算） |

### 整理

| | WHERE | HAVING |
|---|---|---|
| 一次看什麼 | **一個學生**（一列） | **一個班級**（一組） |
| 丟掉的是 | 個別學生 | 整個班級 |
| 能用 COUNT、AVG 嗎 | ❌ | ✅ |
| 本課例子 | `WHERE score >= 70` | `HAVING COUNT(*) >= 2` |

接下來用題庫的考試再做一次。

## 用題庫做一次：題數超過 5 題的考試

想查「題數超過 5 題的考試」：
```sql
SELECT exam_id, COUNT(*) AS 題數
FROM questions
GROUP BY exam_id
HAVING COUNT(*) > 5;
```

輸入資料：先不加 HAVING，各考試的題數（2-2 課的結果）

| exam_id | 題數 | `COUNT(*) > 5`？ |
|---|---|---|
| 1 | 6 | ✅ 留下 |
| 2 | 7 | ✅ 留下 |
| 3 | 6 | ✅ 留下 |
| 4 | 6 | ✅ 留下 |
| 5 | 5 | ❌ 丟掉（5 不大於 5） |

結果：

| exam_id | 題數 |
|---|---|
| 1 | 6 |
| 2 | 7 |
| 3 | 6 |
| 4 | 6 |

HAVING 一次檢查**一組**，丟掉的是整組（exam 5 整組 5 題），不是個別的題目。

## 🎯 WHERE 和 HAVING 的差別（必考）

| | WHERE | HAVING |
|---|---|---|
| 篩選的對象 | **每一列**（分組前） | **每一組**（分組後） |
| 執行時機 | GROUP BY **之前** | GROUP BY **之後** |
| 能不能用彙總函數 | ❌ **不行** | ✅ 可以 |
| 一定要搭配 GROUP BY 嗎 | 不用 | 通常搭配（沒有 GROUP BY 時，整張表當成一組） |

```
原始資料 ──WHERE篩選列──▶ 剩下的列 ──GROUP BY──▶ 各組 ──HAVING篩選組──▶ 結果
```

### 為什麼 WHERE 不能用彙總函數

```sql
-- ❌ 錯誤
SELECT exam_id, COUNT(*) FROM questions
WHERE COUNT(*) > 5
GROUP BY exam_id;
```
WHERE 執行的時候還沒分組，一次只看**一列**，「一列的 COUNT」沒有意義。

在 SQLite 執行會出現錯誤訊息：`misuse of aggregate: COUNT()`（彙總函數用錯地方）。

## 兩者一起用

```sql
SELECT exam_id, COUNT(*) AS 題數
FROM questions
WHERE score = 2              -- 先排除不是 2 分的題目（篩列）
GROUP BY exam_id
HAVING COUNT(*) >= 6;        -- 再留下 2 分題目有 6 題以上的考試（篩組）
```

一步一步看：

| exam_id | 原本題數 | ① WHERE `score = 2` 後剩下 | ② HAVING `COUNT(*) >= 6` |
|---|---|---|---|
| 1 | 6 | **0**（6 題都是 1.5 或 2.5 分），整組消失 | — |
| 2 | 7 | 7 | ✅ 留下 |
| 3 | 6 | 6 | ✅ 留下 |
| 4 | 6 | 6 | ✅ 留下 |
| 5 | 5 | 5 | ❌ 丟掉 |

結果：

| exam_id | 題數 |
|---|---|
| 2 | 7 |
| 3 | 6 |
| 4 | 6 |

- exam 1 是被 **WHERE** 濾掉的：沒有任何一列通過，分組時根本不會出現這一組
- exam 5 是被 **HAVING** 濾掉的：有這一組，但題數不夠

## 💼 效能小技巧

能用 WHERE 篩選的條件，就**不要放到 HAVING**：

```sql
-- 比較慢：先把所有考試都分組計算，再丟掉不要的
SELECT exam_id, COUNT(*) FROM questions
GROUP BY exam_id
HAVING exam_id IN (1, 2);

-- 比較快：先篩掉不要的資料，再分組
SELECT exam_id, COUNT(*) FROM questions
WHERE exam_id IN (1, 2)
GROUP BY exam_id;
```

兩種寫法的結果完全一樣：

| exam_id | COUNT(*) |
|---|---|
| 1 | 6 |
| 2 | 7 |

差別在過程：HAVING 寫法要先把 30 題分成 5 組再丟掉 3 組；WHERE 寫法一開始就只拿 13 題來分組。

**判斷原則**：條件裡**有彙總函數**才放 HAVING，其他都放 WHERE。

## 💼 實用範例：找出重複資料

工作上很常用 `GROUP BY ... HAVING COUNT(*) > 1` 找重複資料：

```sql
-- 找出被作答超過一次的題目
SELECT question_id, COUNT(*)
FROM practice_log
GROUP BY question_id
HAVING COUNT(*) > 1;
```

輸入資料：`practice_log` 有 10 筆作答，question_id 依序是 1、2、4、8、8、13、14、16、19、22。

結果：

| question_id | COUNT(*) |
|---|---|
| 8 | 2 |

分組後只有第 8 題這一組有 2 筆（11/2 答錯、11/5 答對），其他題目都只有 1 筆，被 HAVING 丟掉。

## 小測驗

1. 下列關於 WHERE 與 HAVING 的敘述，何者錯誤？
   (A) WHERE 在 GROUP BY 之前執行
   (B) HAVING 可以使用彙總函數
   (C) WHERE 可以使用彙總函數
   (D) HAVING 用來篩選分組後的結果

2. 要查詢「員工人數超過 10 人的部門」，條件應放在？
   (A) WHERE COUNT(\*) > 10 (B) HAVING COUNT(\*) > 10
   (C) ORDER BY COUNT(\*) > 10 (D) GROUP BY COUNT(\*) > 10

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)**
</details>
