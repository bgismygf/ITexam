# 3-3 LEFT / RIGHT / FULL OUTER JOIN 🎯💼

## 問題

想列出「每一題的作答次數」，用 INNER JOIN：
```sql
SELECT q.question_id, COUNT(*)
FROM questions q
JOIN practice_log p ON q.question_id = p.question_id
GROUP BY q.question_id;
```
結果只有 9 題。**沒被作答過的 21 題不見了**，因為 INNER JOIN 只保留兩邊都對得上的資料。

這時候就需要 **OUTER JOIN（外部合併）**。

## 三種 OUTER JOIN

| 類型 | 保留哪邊的全部資料 | 對不上的地方 |
|---|---|---|
| `LEFT JOIN` | **左表**（FROM 後面那張）全部保留 | 右表欄位填 NULL |
| `RIGHT JOIN` | **右表**（JOIN 後面那張）全部保留 | 左表欄位填 NULL |
| `FULL OUTER JOIN` | **兩邊**全部保留 | 對不上的那邊填 NULL |

`LEFT JOIN` 也可以寫成 `LEFT OUTER JOIN`，`OUTER` 可省略。

```
INNER JOIN         LEFT JOIN          RIGHT JOIN         FULL OUTER JOIN
 A    B             A    B             A    B             A    B
┌──┬──┬──┐        ┌──┬──┬──┐        ┌──┬──┬──┐        ┌──┬──┬──┐
│  │██│  │        │██│██│  │        │  │██│██│        │██│██│██│
└──┴──┴──┘        └──┴──┴──┘        └──┴──┴──┘        └──┴──┴──┘
```

## 先看一個簡單例子：學生和社團

用 3-2 課的兩張小表（建表 SQL 見 3-2 課）。重點是兩個對不上的地方：**阿強**沒有社團、**熱舞社**沒有學生。

**my_students（學生）**

| sid | name | club_id |
|---|---|---|
| 1 | 小明 | 1 |
| 2 | 小華 | 1 |
| 3 | 小美 | 2 |
| 4 | 阿強 | NULL |

**my_clubs（社團）**

| club_id | club_name |
|---|---|
| 1 | 程式社 |
| 2 | 攝影社 |
| 3 | 熱舞社 |

四種 JOIN 只差在 JOIN 前面的關鍵字，其他都一樣：

```sql
SELECT s.name, c.club_name
FROM my_students s            -- 左表
____ JOIN my_clubs c          -- 右表；____ 換成 INNER / LEFT / RIGHT / FULL OUTER
  ON s.club_id = c.club_id;
```

### INNER JOIN：兩邊都對得上的才留下（3-2 課）

| name | club_name |
|---|---|
| 小明 | 程式社 |
| 小華 | 程式社 |
| 小美 | 攝影社 |

3 列。阿強、熱舞社都不見。

### LEFT JOIN：左表（學生）全部留下

| name | club_name |
|---|---|
| 小明 | 程式社 |
| 小華 | 程式社 |
| 小美 | 攝影社 |
| 阿強 | **NULL** |

4 列。每個學生都在，**阿強**對不到社團，社團欄位填 NULL。熱舞社還是不見（它在右表）。

### RIGHT JOIN：右表（社團）全部留下

| name | club_name |
|---|---|
| 小明 | 程式社 |
| 小華 | 程式社 |
| 小美 | 攝影社 |
| **NULL** | 熱舞社 |

4 列。每個社團都在，**熱舞社**對不到學生，學生欄位填 NULL。阿強不見（他在左表）。

### FULL OUTER JOIN：兩邊全部留下

| name | club_name |
|---|---|
| 小明 | 程式社 |
| 小華 | 程式社 |
| 小美 | 攝影社 |
| 阿強 | NULL |
| NULL | 熱舞社 |

5 列。阿強、熱舞社都在，各自缺的那一邊填 NULL。

### 整理

| 寫法 | 小明、小華、小美 | 阿強（沒社團） | 熱舞社（沒學生） | 列數 |
|---|---|---|---|---|
| `INNER JOIN` | ✅ | ❌ | ❌ | 3 |
| `LEFT JOIN` | ✅ | ✅ 社團填 NULL | ❌ | 4 |
| `RIGHT JOIN` | ✅ | ❌ | ✅ 學生填 NULL | 4 |
| `FULL OUTER JOIN` | ✅ | ✅ | ✅ | 5 |

💡 記法：LEFT／RIGHT 指的是「**哪一邊的表要全部留下**」，看表寫在 JOIN 的**前面（左）還是後面（右）**。

### 兩個常見用法

**① 找出「沒有對應資料」的：** LEFT JOIN 之後，留下右表是 NULL 的列

```sql
-- 沒有人參加的社團
SELECT c.club_name
FROM my_clubs c
LEFT JOIN my_students s ON s.club_id = c.club_id
WHERE s.sid IS NULL;
```

| club_name |
|---|
| 熱舞社 |

（這次社團表放在左邊，所以要全部留下的是社團。）

**② 計數要包含 0：** 每個社團各有幾人

```sql
SELECT c.club_name, COUNT(s.sid) AS 人數
FROM my_clubs c
LEFT JOIN my_students s ON s.club_id = c.club_id
GROUP BY c.club_id;
```

| club_name | 人數 |
|---|---|
| 程式社 | 2 |
| 攝影社 | 1 |
| 熱舞社 | **0** |

⚠️ 這裡要寫 `COUNT(s.sid)`，不能寫 `COUNT(*)`：熱舞社 LEFT JOIN 之後有一列（學生欄位都是 NULL），`COUNT(*)` 數列數會得到 **1**；`COUNT(s.sid)` 不算 NULL，才是正確的 0。

接下來用題庫做一次，觀念完全相同。

## LEFT JOIN 範例

```sql
SELECT q.question_id, p.log_id, p.is_correct
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id;
```

輸入資料和 3-2 課相同：questions 30 題；practice_log 10 筆，作答過的題目是 1、2、4、8、8、13、14、16、19、22。

結果（共 31 列，這裡列前 10 列）：

| question_id | log_id | is_correct | 說明 |
|---|---|---|---|
| 1 | 1 | 1 | |
| 2 | 2 | 0 | |
| 3 | **NULL** | **NULL** | 沒被作答過，右表欄位填 NULL |
| 4 | 3 | 1 | |
| 5 | **NULL** | **NULL** | 沒被作答過 |
| 6 | **NULL** | **NULL** | 沒被作答過 |
| 7 | **NULL** | **NULL** | 沒被作答過 |
| 8 | 4 | 0 | 第 8 題作答兩次，出現兩列 |
| 8 | 5 | 1 | |
| 9 | **NULL** | **NULL** | 沒被作答過 |
| … | … | … | |

INNER JOIN 和 LEFT JOIN 的筆數比較：

| | INNER JOIN（3-2 課） | LEFT JOIN |
|---|---|---|
| 對得上的 9 題 | 10 列（第 8 題兩列） | 10 列 |
| 沒作答過的 21 題 | 0 列（消失） | 21 列（右邊填 NULL） |
| **合計** | **10** | **31** |

### 每題作答次數（包含 0 次）

```sql
SELECT q.question_id, COUNT(p.log_id) AS 作答次數
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id
GROUP BY q.question_id;
```

⚠️ 這裡要用 `COUNT(p.log_id)`，不能用 `COUNT(*)`：
- `COUNT(*)` 會把「填 NULL 的那一列」也算成 1
- `COUNT(p.log_id)` 忽略 NULL，沒作答的題目才會是 0

結果（共 30 列，每題一列，這裡列前 9 題），並多放一欄 `COUNT(*)` 對照：

| question_id | COUNT(p.log_id)（作答次數） | COUNT(*) |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 1 | 1 |
| 3 | **0** | **1** ❌ |
| 4 | 1 | 1 |
| 5 | **0** | **1** ❌ |
| 6 | **0** | **1** ❌ |
| 7 | **0** | **1** ❌ |
| 8 | 2 | 2 |
| 9 | **0** | **1** ❌ |

有作答過的題目，兩種寫法一樣；沒作答過的題目，`COUNT(*)` 錯算成 1 次。

## 💼 經典用法：找出「沒有對應資料」的列

```sql
-- 從來沒被作答過的題目
SELECT q.question_id, q.content
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id
WHERE p.log_id IS NULL;
```

過程：先 LEFT JOIN 得到上面的 31 列，再用 WHERE 只留下 `log_id` 是 NULL（右邊對不到）的列。

結果：**21 題**，question_id 是 3、5、6、7、9、10、11、12、15、17、18、20、21、23、24、25、26、27、28、29、30（content 欄省略）。剛好是 30 題扣掉作答過的 9 題。

這個 **LEFT JOIN + IS NULL** 的寫法在工作上非常常用：
- 沒有下過訂單的會員
- 沒有被指派任務的員工
- 匯入資料時，找出對不到主檔的資料

## ⚠️ 陷阱：條件放 ON 還是 WHERE

對 LEFT JOIN 來說，**右表的條件**放在 ON 和 WHERE，結果不一樣：

```sql
-- A：條件放 ON → 每一題都保留，只是「答對的紀錄」才接上
SELECT q.question_id, p.log_id
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id AND p.is_correct = 1;

-- B：條件放 WHERE → 先 LEFT JOIN，再把 is_correct 不是 1 的列（包括 NULL）篩掉
--    結果變得跟 INNER JOIN 一樣，LEFT JOIN 白寫了
SELECT q.question_id, p.log_id
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id
WHERE p.is_correct = 1;
```

實際結果對照（前 10 題；practice_log 中答對的是 log 1、3、5、7、9）：

| question_id | 作答紀錄 | A：條件放 ON 的 log_id | B：條件放 WHERE |
|---|---|---|---|
| 1 | log 1 答對 | 1 | 1 |
| 2 | log 2 答錯 | NULL | （消失） |
| 3 | 沒作答 | NULL | （消失） |
| 4 | log 3 答對 | 3 | 3 |
| 5～7 | 沒作答 | NULL | （消失） |
| 8 | log 4 答錯、log 5 答對 | 5 | 5 |
| 9、10 | 沒作答 | NULL | （消失） |
| **全部合計** | | **30 列** | **5 列**（第 1、4、8、14、19 題） |

- A：30 題全部保留。答錯的紀錄（log 2、log 4）在 ON 階段就沒接上，所以第 2 題顯示 NULL，第 8 題只接上答對的 log 5
- B：先 LEFT JOIN 出 31 列，WHERE 再把 `is_correct` 是 0 或 NULL 的列丟掉，沒作答的題目全部消失，結果跟 INNER JOIN 一樣

**原則**：想要保留左表全部資料時，右表的篩選條件要放在 **ON**。

## RIGHT JOIN 與 FULL OUTER JOIN

- `A RIGHT JOIN B` 等於 `B LEFT JOIN A`。實務上大家幾乎都用 LEFT JOIN，
  把「要全部保留的表」放在左邊，比較好讀
- `FULL OUTER JOIN` 用在兩邊都可能有對不上的資料，例如比對兩份名單的差異

RIGHT JOIN 範例：把前面「每題的作答紀錄」改成 RIGHT JOIN 的寫法，questions 放在**右邊**（只看第 1～5 題）：

```sql
-- RIGHT JOIN：保留右表 questions 的每一題
SELECT q.question_id, p.log_id, p.is_correct
FROM practice_log p
RIGHT JOIN questions q ON q.question_id = p.question_id
WHERE q.question_id <= 5
ORDER BY q.question_id;

-- 等價的 LEFT JOIN：兩張表對調，questions 放左邊
SELECT q.question_id, p.log_id, p.is_correct
FROM questions q
LEFT JOIN practice_log p ON q.question_id = p.question_id
WHERE q.question_id <= 5
ORDER BY q.question_id;
```

兩句的結果完全相同：

| question_id | log_id | is_correct |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 0 |
| 3 | NULL | NULL |
| 4 | 3 | 1 |
| 5 | NULL | NULL |

- 右表 questions 的第 1～5 題全部保留；第 3、5 題沒有作答紀錄，左表 practice_log 的欄位填 NULL
- 不加 WHERE 的話，兩句都是 31 列，和本課開頭的 LEFT JOIN 範例一樣
- 判斷「哪邊全部保留」看的是寫在 JOIN **前面還是後面**，不是 ON 裡面誰寫在前面

FULL OUTER JOIN 範例：比對「資料庫章節的題目」和「作答過的題目」兩份名單（括號裡的子查詢是 4-1 課的內容，先把它們當成兩張表）：

```sql
SELECT d.question_id AS 資料庫題, p.question_id AS 作答過
FROM (SELECT question_id FROM question_topics WHERE topic_id = 1) d
FULL OUTER JOIN (SELECT DISTINCT question_id FROM practice_log) p
  ON d.question_id = p.question_id
ORDER BY COALESCE(d.question_id, p.question_id);   -- 依題號排序，哪一邊有值就用哪一邊
```

輸入資料：

| 名單 | 題號 |
|---|---|
| d：資料庫章節 | 1、2、7、8、13、19、20、25 |
| p：作答過 | 1、2、4、8、13、14、16、19、22 |

結果（12 列，依題號排列）：

| 資料庫題 | 作答過 | 說明 |
|---|---|---|
| 1 | 1 | 兩邊都有 |
| 2 | 2 | 兩邊都有 |
| NULL | 4 | 只在 p：作答過，但不是資料庫題 |
| 7 | NULL | 只在 d：資料庫題，還沒作答 |
| 8 | 8 | 兩邊都有 |
| 13 | 13 | 兩邊都有 |
| NULL | 14 | 只在 p |
| NULL | 16 | 只在 p |
| 19 | 19 | 兩邊都有 |
| 20 | NULL | 只在 d |
| NULL | 22 | 只在 p |
| 25 | NULL | 只在 d |

兩邊對不上的資料**都保留**，缺的那邊填 NULL。這和 3-6 課的集合運算是同一組資料，可以對照看：兩邊都有＝INTERSECT，只在 d＝`d EXCEPT p`，只在 p＝`p EXCEPT d`。

> ⚠️ SQLite 3.39 版（2022 年）才支援 RIGHT 和 FULL OUTER JOIN。
> 如果 DB Browser 執行時出現錯誤，表示內建的 SQLite 版本太舊，請更新 DB Browser。
> **MySQL 不支援 FULL OUTER JOIN**，要用 `LEFT JOIN ... UNION ... RIGHT JOIN` 代替。

## 小測驗

1. 表 A 有 5 筆資料，表 B 有 3 筆。A LEFT JOIN B 的結果至少有幾筆？
   (A) 0 (B) 3 (C) 5 (D) 15

2. 要找出「從未下訂單的客戶」，下列何者正確？（customers c, orders o）
   (A) `c JOIN o ON c.id = o.cid WHERE o.id IS NULL`
   (B) `c LEFT JOIN o ON c.id = o.cid WHERE o.id IS NULL`
   (C) `c LEFT JOIN o ON c.id = o.cid WHERE o.id IS NOT NULL`
   (D) `c RIGHT JOIN o ON c.id = o.cid WHERE c.id IS NULL`

<details>
<summary>看答案</summary>

1. **(C)**。LEFT JOIN 保留左表全部 5 筆；如果一筆對到多筆，結果會更多
2. **(B)**
</details>
