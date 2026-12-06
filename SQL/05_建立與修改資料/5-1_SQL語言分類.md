# 5-1 SQL 語言分類：DDL / DML / DCL / TCL 🎯

> 本課只有觀念，沒有練習檔。這是**考試非常常考**的題型。

## 🔰 初學者版：先看這裡

> 第一次讀這課，先讀完這一段，看懂了再往下讀完整版。
> 整段都用同一個比喻：**管理一棟出租公寓**。

### 1. SQL 指令分成四類，就像管公寓的四種工作

| 類別 | 公寓比喻 | 管的是什麼 | 指令 |
|---|---|---|---|
| **DDL**（定義） | 蓋房子、改格局、拆房子 | 表的**結構** | `CREATE`、`ALTER`、`DROP`、`TRUNCATE` |
| **DML**（操作） | 房客搬家具進出 | 表裡的**資料** | `SELECT`、`INSERT`、`UPDATE`、`DELETE` |
| **DCL**（控制） | 發鑰匙、收鑰匙 | 誰有**權限** | `GRANT`、`REVOKE` |
| **TCL**（交易） | 簽約確認、反悔取消 | **交易**要不要生效 | `COMMIT`、`ROLLBACK` |

### 2. 用英文第二個字母記

DDL、DML、DCL、TCL 的差別就在中間那個字：

- D**D**L → **D**efinition（定義）→ 結構
- D**M**L → **M**anipulation（操作）→ 資料
- D**C**L → **C**ontrol（控制）→ 權限
- **T**CL → **T**ransaction（交易）

### 3. 最容易搞混的兩組

| 改「房子」（DDL） | 改「家具」（DML） |
|---|---|
| `ALTER`：改格局（加一個欄位） | `UPDATE`：換家具（改某筆資料） |
| `DROP`：整棟拆掉（表不見） | `DELETE`：搬走家具（資料刪掉，表還在） |

⚠️ `TRUNCATE` 雖然是「清空資料」，但它屬於 **DDL**，這是考試最愛考的陷阱。

### 初學者的閱讀順序

| 順序 | 讀哪一節 | 說明 |
|---|---|---|
| 1 | 四大類 | **必背**，先背「類別 → 管什麼 → 指令」 |
| 2 | 記憶方法 | 用比喻幫助記憶 |
| 3 | 容易混淆的地方 1、2 | ALTER/UPDATE、DROP/DELETE、TRUNCATE 是 DDL |
| 4 | 容易混淆的地方 3（DDL 自動 COMMIT） | **第一次可以先跳過**，讀完第 7 單元交易再回來看 |

### 初學者小測驗

1. `GRANT`（給權限）屬於哪一類？
   (A) DDL (B) DCL
2. 要修改某位學生的電話號碼，要用哪個指令？
   (A) ALTER (B) UPDATE
3. `TRUNCATE` 屬於哪一類？
   (A) DDL (B) DML

<details>
<summary>看答案</summary>

1. **(B)** DCL 管權限
2. **(B)** 改「資料」用 UPDATE；ALTER 是改「結構」
3. **(A)** DDL，雖然效果是清空資料
</details>

---

以下是**完整版**（考試程度）。

## 四大類

| 分類 | 全名 | 中文 | 作用 | 指令 |
|---|---|---|---|---|
| **DDL** | Data **Definition** Language | 資料**定義**語言 | 定義、修改**結構**（表、索引、檢視表） | `CREATE`、`ALTER`、`DROP`、`TRUNCATE` |
| **DML** | Data **Manipulation** Language | 資料**操作**語言 | 操作表裡的**資料** | `SELECT`、`INSERT`、`UPDATE`、`DELETE` |
| **DCL** | Data **Control** Language | 資料**控制**語言 | 控制**權限** | `GRANT`、`REVOKE` |
| **TCL** | **Transaction** Control Language | **交易**控制語言 | 控制**交易** | `COMMIT`、`ROLLBACK`、`SAVEPOINT` |

有些教科書會再把 `SELECT` 獨立出來，稱為 **DQL（Data Query Language，資料查詢語言）**。
考試時如果選項沒有 DQL，`SELECT` 就屬於 **DML**。

## 💡 記憶方法

- **DDL** → **D**efinition → 蓋房子、改格局、拆房子（**結構**）
  - CREATE 蓋、ALTER 改、DROP 拆、TRUNCATE 清空（但房子留著）
- **DML** → **M**anipulation → 搬家具進出（**資料**）
  - INSERT 搬進、UPDATE 換、DELETE 搬出、SELECT 看
- **DCL** → **C**ontrol → 發鑰匙、收鑰匙（**權限**）
  - GRANT 給、REVOKE 收回
- **TCL** → **T**ransaction → 存檔、讀檔（**交易**）
  - COMMIT 確認、ROLLBACK 復原

## 🎯 容易混淆的地方

### 1. 名稱相似的指令

| 結構（DDL） | 資料（DML） |
|---|---|
| `CREATE` 建立表 | `INSERT` 新增資料 |
| `ALTER` 修改表結構 | `UPDATE` 修改資料 |
| `DROP` 刪除表 | `DELETE` 刪除資料 |

⚠️ **`ALTER` vs `UPDATE`**：ALTER 改「表的結構」（例如加一個欄位），UPDATE 改「表裡的資料」。
⚠️ **`DROP` vs `DELETE`**：DROP 把整張表（含結構）刪掉，DELETE 只刪資料、表還在。

### 2. TRUNCATE 是 DDL，不是 DML

雖然 TRUNCATE 的效果是「清空資料」，但它屬於 **DDL**。5-5 課會比較 DELETE / TRUNCATE / DROP。

### 3. DDL 通常會自動 COMMIT

在 Oracle、MySQL 中，執行 DDL 會**自動提交**目前的交易，無法 ROLLBACK。
（SQL Server、PostgreSQL、SQLite 的 DDL 則可以包在交易裡 ROLLBACK）

## 小測驗

1. 下列何者屬於 DDL？
   (A) INSERT (B) UPDATE (C) ALTER (D) GRANT

2. 下列何者屬於 DCL？
   (A) COMMIT (B) REVOKE (C) DELETE (D) DROP

3. 要修改資料表中某一筆資料的值，應使用？
   (A) ALTER (B) UPDATE (C) MODIFY (D) CHANGE

4. TRUNCATE 屬於哪一類？
   (A) DDL (B) DML (C) DCL (D) TCL

<details>
<summary>看答案</summary>

1. **(C)**
2. **(B)**
3. **(B)**
4. **(A)**
</details>
