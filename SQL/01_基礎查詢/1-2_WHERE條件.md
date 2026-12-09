# 1-2 WHERE 條件 🎯💼

## 觀念

`WHERE` 用來**篩選列（Row）**，只留下符合條件的資料。

```sql
SELECT 欄位
FROM 資料表
WHERE 條件;
```

例如：「給我 **113 年**的考試」
```sql
SELECT * FROM exams
WHERE year = 113;
```

輸入資料（`exams` 表，只列本課用到的欄位）：

| exam_id | year | subject |
|---|---|---|
| 1 | 110 | 計算機原理 |
| 2 | 111 | 計算機原理 |
| 3 | 112 | 網路概論 |
| 4 | 113 | 計算機原理 |
| 5 | 113 | 網路概論 |

結果（7 個欄位都會列出，這裡只列 3 欄）：

| exam_id | year | subject |
|---|---|---|
| 4 | 113 | 計算機原理 |
| 5 | 113 | 網路概論 |

資料庫逐列檢查 `year = 113`，只有第 4、5 列成立，其他 3 列被濾掉。欄位不受影響，**WHERE 只減少列數**。

## 比較運算子

| 運算子 | 意思 | 範例 |
|---|---|---|
| `=` | 等於 | `year = 113` |
| `<>` 或 `!=` | 不等於 | `subject <> '網路概論'` |
| `>` | 大於 | `score > 2` |
| `>=` | 大於等於 | `score >= 2` |
| `<` | 小於 | `year < 112` |
| `<=` | 小於等於 | `year <= 112` |

⚠️ SQL 的「等於」是**一個** `=`，不是程式語言常見的 `==`。
`<>` 是 SQL 標準寫法，`!=` 大部分資料庫也支援。

實際跑兩個例子（exams 共 5 份考試）：

```sql
SELECT exam_id, year, subject FROM exams WHERE subject <> '網路概論';
SELECT exam_id, year, subject FROM exams WHERE year >= 112;
```

| exam_id | year | subject | `subject <> '網路概論'` | `year >= 112` |
|---|---|---|---|---|
| 1 | 110 | 計算機原理 | ✅ | |
| 2 | 111 | 計算機原理 | ✅ | |
| 3 | 112 | 網路概論 | | ✅ |
| 4 | 113 | 計算機原理 | ✅ | ✅ |
| 5 | 113 | 網路概論 | | ✅ |
| **筆數** | | | **3** | **3** |

- `<>`：科目**不是**網路概論的 3 份
- `>=` 包含等於：112 年那一份也算進去。改成 `year > 112` 就只剩 113 年的 2 份

## 文字要加單引號

```sql
WHERE subject = '網路概論'    -- ✅ 正確
WHERE subject = 網路概論      -- ❌ 會被當成欄位名稱
WHERE subject = "網路概論"    -- ❌ 雙引號代表名稱（欄位），不是文字
```

單引號和雙引號的完整差別，見 1-5 課。

## 邏輯運算子：AND、OR、NOT

| 運算子 | 意思 | 範例 |
|---|---|---|
| `AND` | 兩個條件**都要**成立 | `year = 113 AND subject = '網路概論'` |
| `OR` | **任一個**條件成立就可以 | `year = 110 OR year = 113` |
| `NOT` | 條件**相反** | `NOT subject = '網路概論'` |

NOT 的實際結果：

```sql
SELECT exam_id, year, subject FROM exams WHERE NOT subject = '網路概論';
SELECT exam_id, year, subject FROM exams WHERE NOT (year = 113 AND subject = '網路概論');
```

| exam_id | year | subject | `NOT subject = '網路概論'` | `NOT (year = 113 AND subject = '網路概論')` |
|---|---|---|---|---|
| 1 | 110 | 計算機原理 | ✅ | ✅ |
| 2 | 111 | 計算機原理 | ✅ | ✅ |
| 3 | 112 | 網路概論 | | ✅ |
| 4 | 113 | 計算機原理 | ✅ | ✅ |
| 5 | 113 | 網路概論 | | |
| **筆數** | | | **3** | **4** |

- `NOT subject = '網路概論'` 和上面的 `subject <> '網路概論'` 結果一樣
- 第二句的 NOT 作用在**整個括號**：括號裡只有第 5 份成立，NOT 之後就是「除了第 5 份以外」的 4 份

### ⚠️ 優先順序：NOT > AND > OR

這是新手最常出錯的地方：

```sql
-- 想要：113 年的考試，科目是計算機原理或網路概論
-- ❌ 錯誤寫法
WHERE year = 113 AND subject = '計算機原理' OR subject = '網路概論'
-- 實際被解讀成：(year = 113 AND subject = '計算機原理') OR subject = '網路概論'
-- 結果會把 112 年的網路概論也查出來！

-- ✅ 正確寫法：加括號
WHERE year = 113 AND (subject = '計算機原理' OR subject = '網路概論')
```

用上面的 `exams` 表實際跑兩種寫法（`SELECT exam_id, year, subject FROM exams WHERE ...`）：

| exam_id | year | subject | ❌ 沒加括號 | ✅ 加括號 |
|---|---|---|---|---|
| 1 | 110 | 計算機原理 | | |
| 2 | 111 | 計算機原理 | | |
| 3 | 112 | 網路概論 | **查出來** | |
| 4 | 113 | 計算機原理 | 查出來 | 查出來 |
| 5 | 113 | 網路概論 | 查出來 | 查出來 |
| **筆數** | | | **3** | **2** |

第 3 列是 112 年，不符合「113 年」的需求，但沒加括號時 `OR subject = '網路概論'` 自己單獨成立，所以被查出來。

💡 **習慣**：只要 `AND` 和 `OR` 同時出現，就加括號，不要靠記優先順序。

## 💼 工作小技巧

- 在正式資料庫執行 `UPDATE` 或 `DELETE` 之前，**先用 `SELECT ... WHERE` 確認會影響哪些資料**，
  確認無誤再改成 UPDATE / DELETE（第 5 單元會再強調）
- 數字欄位不要加引號比較，例如 `year = '113'`。有些資料庫會自動轉型，但會影響效能，
  甚至造成索引失效（第 8 單元）

## 🎯 考試重點

- `WHERE` 對應關聯代數的**選擇（Selection, σ）**：選出特定的「列」
- 分清楚：**選擇 σ 選列（WHERE）**，**投影 π 選欄（SELECT）**

## 小測驗

1. 下列哪一個條件，可以查出「110 年或 111 年，且配分大於 2」的題目？（假設表中有 year 和 score）
   (A) `year = 110 OR year = 111 AND score > 2`
   (B) `(year = 110 OR year = 111) AND score > 2`
   (C) `year = 110 AND year = 111 AND score > 2`
   (D) `year = 110 OR (year = 111 AND score > 2)`

2. SQL 中的 WHERE 子句，對應關聯代數的哪一種運算？
   (A) 投影 (B) 選擇 (C) 合併 (D) 除法

<details>
<summary>看答案</summary>

1. **(B)**。(A) 和 (D) 意思相同，因為 AND 比 OR 優先；(C) 一個年度不可能同時是 110 又是 111，永遠查不到資料。
2. **(B)** 選擇 σ
</details>
