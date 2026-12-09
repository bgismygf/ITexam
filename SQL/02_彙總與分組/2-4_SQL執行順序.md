# 2-4 SQL 的執行順序 🎯💼

## 🔰 初學者版：先看這裡

> 第一次讀這課，先讀完這一段，看懂了再往下讀完整版。
> 整段都用同一個比喻：**老師從全校考卷中挑資料做報告**。

### 1. 寫的順序 ≠ 做的順序

SQL 是從 `SELECT` 開始寫，但資料庫**不是**從 SELECT 開始做。就像點菜時先說「我要一份牛肉麵」，但廚房是先拿材料、再煮、最後才裝碗。

### 2. 老師做報告的步驟

| 步驟 | SQL | 老師在做什麼 |
|---|---|---|
| 1 | `FROM` | 把**全校考卷**搬過來 |
| 2 | `WHERE` | 挑出**數學科**的考卷（一張一張篩） |
| 3 | `GROUP BY` | 依**班級**分成好幾疊 |
| 4 | `HAVING` | 只留**超過 30 張**的那幾疊（一疊一疊篩） |
| 5 | `SELECT` | 決定報告上要寫哪些欄位，例如「班級、平均分數」 |
| 6 | `ORDER BY` | 依平均分數**排名** |
| 7 | `LIMIT` | 只報告**前 3 名** |

口訣：**從哪拿 → 篩列 → 分組 → 篩組 → 選欄 → 排序 → 取幾筆**

### 3. 知道順序，就知道為什麼會出錯

- **WHERE 不能用 `COUNT()`、`AVG()`**：第 2 步還沒分組（第 3 步），根本還沒辦法算每組的數量
- **WHERE 不能用 SELECT 取的別名**：別名在第 5 步才取，第 2 步還不認識它
- **ORDER BY 可以用別名**：第 6 步在第 5 步之後，別名已經有了

### 初學者的閱讀順序

| 順序 | 讀哪一節 | 說明 |
|---|---|---|
| 1 | 書寫順序 vs 執行順序 | **先背執行順序**，這是考試重點 |
| 2 | 用一個例子跑一遍 | 一步一步看資料怎麼變少 |
| 3 | 用執行順序解釋常見問題 | 對照上面第 3 點 |
| 4 | 單元總整理 | 當成整個第 2 單元的複習 |

### 初學者小測驗

1. SQL 最先執行的是哪一個子句？
   (A) SELECT (B) FROM
2. 為什麼 WHERE 不能寫 `COUNT(*) > 5`？
   (A) WHERE 執行時還沒分組 (B) COUNT 是錯誤的函數
3. WHERE 和 HAVING 哪一個先執行？
   (A) WHERE (B) HAVING

<details>
<summary>看答案</summary>

1. **(B)** FROM 先把資料拿出來
2. **(A)** 要篩「組」的條件，請用 HAVING
3. **(A)** 先篩列（WHERE），分組後再篩組（HAVING）
</details>

---

以下是**完整版**（考試程度）。

## 觀念

SQL 的**書寫順序**和**執行順序**不一樣。搞懂執行順序，很多「為什麼這樣寫會錯」的問題就迎刃而解。

## 書寫順序 vs 執行順序

| 書寫順序 | 子句 | 執行順序 |
|:-:|---|:-:|
| 1 | `SELECT` | **5** |
| 2 | `FROM` | **1** |
| 3 | `WHERE` | **2** |
| 4 | `GROUP BY` | **3** |
| 5 | `HAVING` | **4** |
| 6 | `ORDER BY` | **6** |
| 7 | `LIMIT` | **7** |

### 🎯 執行順序（背起來）

```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

💡 **口訣**：「**從哪**拿（FROM）→ **篩**列（WHERE）→ **分**組（GROUP BY）→ **篩**組（HAVING）→ **選**欄（SELECT）→ **排**序（ORDER BY）→ **取**幾筆（LIMIT）」

## 用一個例子跑一遍

```sql
SELECT exam_id, COUNT(*) AS 題數
FROM questions
WHERE score = 2
GROUP BY exam_id
HAVING COUNT(*) >= 6
ORDER BY 題數 DESC
LIMIT 2;
```

| 步驟 | 動作 | 剩下的資料 |
|---|---|---|
| 1. FROM | 拿出 questions 全部 30 列 | 30 列 |
| 2. WHERE | 只留 score = 2 的列 | 24 列（第 1 份考試的 6 題被排除） |
| 3. GROUP BY | 依 exam_id 分組 | 4 組（exam 2、3、4、5） |
| 4. HAVING | 只留題數 ≥ 6 的組 | 3 組（exam 2、3、4） |
| 5. SELECT | 計算要顯示的欄位，建立別名「題數」 | 3 列 |
| 6. ORDER BY | 依題數由大到小 | 3 列（exam 2 排第一） |
| 7. LIMIT | 取前 2 筆 | 2 列 |

每一步之後的資料：

| 步驟後 | exam 1 | exam 2 | exam 3 | exam 4 | exam 5 |
|---|---|---|---|---|---|
| 1. FROM | 6 題 | 7 題 | 6 題 | 6 題 | 5 題 |
| 2. WHERE | 0 題（消失） | 7 題 | 6 題 | 6 題 | 5 題 |
| 4. HAVING | — | 7 ✅ | 6 ✅ | 6 ✅ | 5 ❌ |
| 6. ORDER BY | — | 第 1 | 第 2 或 3 | 第 2 或 3 | — |
| 7. LIMIT 2 | — | 留下 | ？ | ？ | — |

最後結果：

| exam_id | 題數 |
|---|---|
| 2 | 7 |
| 3 | 6 |

⚠️ exam 3 和 exam 4 都是 6 題，第 2 名要從兩者中挑一個。這次跑出來是 exam 3，但**沒有保證**。要固定結果，ORDER BY 要再加一個欄位：`ORDER BY 題數 DESC, exam_id`。

## 用執行順序解釋常見問題

| 問題 | 原因 |
|---|---|
| WHERE 不能用彙總函數 | WHERE（2）在 GROUP BY（3）之前，還沒分組 |
| WHERE 不能用 SELECT 的別名 | WHERE（2）在 SELECT（5）之前，別名還不存在 |
| ORDER BY 可以用別名 | ORDER BY（6）在 SELECT（5）之後，別名已經存在 |
| HAVING 標準上不能用別名 | HAVING（4）在 SELECT（5）之前 |
| GROUP BY 後 SELECT 只能放分組欄位和彙總 | SELECT（5）在 GROUP BY（3）之後，此時每組只剩一列 |

> SQLite 和 MySQL 比較寬鬆，允許在 WHERE、GROUP BY、HAVING 使用別名，
> 但這不是標準，換到 SQL Server 或 Oracle 就會出錯。

⚠️ 這是**邏輯上**的執行順序。資料庫實際執行時會做最佳化（例如先用索引），
但結果一定跟這個邏輯順序一致。

## 單元總整理

```sql
SELECT   欄位, 彙總函數      -- 5. 選欄
FROM     資料表               -- 1. 從哪拿
WHERE    列的條件            -- 2. 篩列（不能用彙總）
GROUP BY 分組欄位             -- 3. 分組
HAVING   組的條件            -- 4. 篩組（可以用彙總）
ORDER BY 排序欄位             -- 6. 排序
LIMIT    筆數;                -- 7. 取幾筆
```

## 小測驗

1. SQL 查詢語句中，下列子句的邏輯執行順序何者正確？
   (A) SELECT → FROM → WHERE → GROUP BY
   (B) FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY
   (C) FROM → SELECT → WHERE → ORDER BY
   (D) WHERE → FROM → GROUP BY → SELECT

2. 為什麼 ORDER BY 可以使用 SELECT 中定義的欄位別名？
   (A) ORDER BY 在 SELECT 之後執行
   (B) ORDER BY 在 SELECT 之前執行
   (C) 別名是全域變數
   (D) 其實不行

<details>
<summary>看答案</summary>

1. **(B)**
2. **(A)**
</details>
