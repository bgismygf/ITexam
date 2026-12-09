# 9-5 SQL Injection 原理與防範 🎯💼

> 資料庫課程和**資通安全類**考試都很常考。也是真實世界中最常見、危害最大的網站漏洞之一
> （長年名列 OWASP Top 10）。

## 🔰 初學者版：先看這裡

> 第一次讀這課，先讀完這一段，看懂了再往下讀完整版。
> 整段都用同一個比喻：**請櫃台人員照紙條辦事**。

### 1. 問題：程式把使用者輸入的字，直接拼進 SQL

很多網站的登入程式長這樣：把你輸入的帳號，**直接接**到 SQL 裡面。

```
SELECT * FROM users WHERE name = '【你輸入的帳號】'
```

就像櫃台人員拿到一張紙條：「請查詢【　　】的資料」，空格由客人自己填，櫃台人員**照著紙條上的字全部照做**。

### 2. 攻擊：在空格裡偷塞指令

如果壞人在帳號欄位輸入：

```
' OR '1'='1
```

拼起來就變成：

```sql
SELECT * FROM users WHERE name = '' OR '1'='1'
```

`'1'='1'` 永遠成立，所以**所有使用者的資料都被查出來**，甚至可以不用密碼就登入。這就是 **SQL Injection（SQL 注入攻擊）**。

就像壞人在紙條空格裡寫「隨便誰，**而且順便把所有人的資料都給我**」，櫃台人員照做了。

### 3. 防範：參數化查詢

最重要的解法是**參數化查詢**：SQL 的結構先寫好，使用者的輸入**只能當成資料**，不會被當成指令執行。

```python
cur.execute("SELECT * FROM users WHERE name = ?", (帳號,))
```

就像櫃台人員只把空格裡的字當成「要查的名字」，不管裡面寫什麼，都不會照著做。

### 初學者的閱讀順序

| 順序 | 讀哪一節 | 說明 |
|---|---|---|
| 1 | 觀念、有漏洞的程式、正常輸入 | 先看正常情況下 SQL 長什麼樣子 |
| 2 | 攻擊 1：繞過登入 | 對照上面第 2 點，看拼起來的 SQL |
| 3 | 防範方法 1：參數化查詢 | **最重要**，110 年考過 |
| 4 | 攻擊 2、攻擊 3 | 知道還可以偷資料、刪資料 |
| 5 | 其他防護措施、不夠安全的做法 | 申論題要寫多種防護時會用到 |

### 初學者小測驗

1. SQL Injection 發生的原因是什麼？
   (A) 程式把使用者輸入直接拼進 SQL 字串 (B) 資料庫沒有建索引
2. 防範 SQL Injection 最重要的方法是？
   (A) 參數化查詢 (B) 把密碼設長一點
3. 輸入 `' OR '1'='1` 為什麼能繞過登入？
   (A) 因為 `'1'='1'` 永遠成立，條件一定為真 (B) 因為密碼剛好是 1

<details>
<summary>看答案</summary>

1. **(A)**
2. **(A)** 使用者的輸入只會被當成資料，不會被當成指令
3. **(A)**
</details>

---

以下是**完整版**（考試程度）。

## 觀念

**SQL 注入（SQL Injection）**：攻擊者在**輸入欄位**中填入 SQL 語法，
如果程式直接把輸入**串接**到 SQL 字串中，攻擊者的語法就會被資料庫執行。

## 原理

### 有漏洞的程式（Python 範例）

```python
username = input("帳號：")
password = input("密碼：")

sql = "SELECT * FROM users WHERE username = '" + username + \
      "' AND password = '" + password + "'"
```

> 以下每個攻擊的結果，都是在**本機記憶體中的 SQLite 示範資料庫**上實際執行的（不是題庫、也不是任何真實網站）。示範用的 users 表：
>
> | user_id | username | password |
> |---|---|---|
> | 1 | admin | Adm!n2026 |
> | 2 | ming | 1234 |
> | 3 | hua | abcd |
>
> （真實系統的密碼要存雜湊值，不能存明碼，這裡只是為了讓結果容易看懂。）

### 正常輸入

帳號 `ming`、密碼 `1234`：
```sql
SELECT * FROM users WHERE username = 'ming' AND password = '1234'
```

| 輸入 | 查到 | 登入結果 |
|---|---|---|
| ming／1234 | 1 列：ming | ✅ 以 ming 登入 |
| ming／xxxx（密碼錯） | 0 列 | ❌ 登入失敗 |

### 攻擊 1：繞過登入

帳號輸入 `' OR '1'='1' --`，密碼隨便打：
```sql
SELECT * FROM users WHERE username = '' OR '1'='1' --' AND password = 'xxx'
```
- `'` 提早結束了字串
- `OR '1'='1'` 永遠成立 → 查出**所有使用者**
- `--` 讓後面的密碼檢查變成**註解**

結果：**不用密碼就登入了**（通常會以第一個使用者，也就是管理員的身分登入）。

實際查到的資料：

| user_id | username | password |
|---|---|---|
| 1 | admin | Adm!n2026 |
| 2 | ming | 1234 |
| 3 | hua | abcd |

3 個使用者**全部**被查出來。登入程式通常只檢查「有沒有查到資料」、再取第一列當作登入的人，所以攻擊者就以 admin 的身分登入了。

小測驗第 2 題的 `admin' --` 也實際試過：拼出 `WHERE username = 'admin' --' AND password = 'xxx'`，只查到 admin 這 1 列，密碼檢查整段變成註解。

### 攻擊 2：竊取其他資料

搜尋框輸入 `' UNION SELECT username, password FROM users --`：
```sql
SELECT title, content FROM articles WHERE title LIKE '%'
UNION SELECT username, password FROM users --%'
```
所有帳號密碼都顯示在搜尋結果裡。（這就是 3-6 課的 UNION）

示範資料的 articles 表只有兩篇文章（「SQL 入門」、「索引」）。正常搜尋 `SQL` 只會查到 1 篇；輸入上面的攻擊字串後，實際的搜尋結果：

| title | content |
|---|---|
| SQL 入門 | SELECT 基本語法 |
| admin | Adm!n2026 |
| hua | abcd |
| ming | 1234 |
| 索引 | B+ Tree |

- `LIKE '%'` 讓所有文章都符合，再用 UNION 接上 users 表的帳號、密碼
- users 的兩欄被塞進 title、content 兩欄顯示：UNION 只要求**欄位數相同、型態相容**（3-6 課），不管欄位的意思
- 結果經過 UNION 去重複，順序被打亂了，但所有帳號密碼都在裡面

### 攻擊 3：破壞資料

輸入 `'; DROP TABLE users; --`：
```sql
SELECT * FROM users WHERE username = ''; DROP TABLE users; --'
```
如果資料庫允許一次執行多句 SQL，整張表就被刪除了。

能不能一次執行多句，要看程式呼叫的是哪個函式。在 Node 內建的 SQLite 實際測試：

| 程式用的函式 | 結果 |
|---|---|
| `exec()`（設計上就是一次執行多句） | `SELECT` 和 `DROP TABLE users` 都執行了，**users 表真的被刪除** |
| `prepare()`（一次只準備一句） | 只執行第一句 SELECT，users 表還在 |

不能靠「剛好用到只執行一句的函式」來防禦：攻擊 1、2 都只用一句 SQL 就成功了。

## 🎯 防範方法

### ✅ 1. 參數化查詢（Parameterized Query / Prepared Statement）——**最重要**

**不要串接字串**，用「佔位符」，把 SQL 結構和資料分開送給資料庫：

```python
# Python + SQLite
sql = "SELECT * FROM users WHERE username = ? AND password = ?"
cursor.execute(sql, (username, password))
```

```csharp
// C# + SQL Server
var cmd = new SqlCommand("SELECT * FROM users WHERE username = @u AND password = @p", conn);
cmd.Parameters.AddWithValue("@u", username);
cmd.Parameters.AddWithValue("@p", password);
```

```java
// Java
PreparedStatement ps = conn.prepareStatement("SELECT * FROM users WHERE username = ? AND password = ?");
ps.setString(1, username);
ps.setString(2, password);
```

**原理**：資料庫先解析 SQL 的**結構**，參數只會被當成「**值**」，
不管裡面有什麼引號、分號、關鍵字，都**不會被當成 SQL 語法執行**。

用同一個示範資料庫，改成參數化查詢 `SELECT * FROM users WHERE username = ? AND password = ?` 實際測試：

| 帳號輸入 | 密碼輸入 | 查到 | 登入結果 |
|---|---|---|---|
| ming | 1234 | 1 列：ming | ✅ 正常登入 |
| `' OR '1'='1' --` | xxx | **0 列** | ❌ 登入失敗 |

攻擊字串整段被當成一個「帳號名稱」，資料庫去找名字就叫 `' OR '1'='1' --` 的使用者，當然找不到。

第 10-1 課會用 Python 實際操作。

### ✅ 2. 其他防護措施（縱深防禦）

| 措施 | 說明 |
|---|---|
| **最小權限** | 應用程式的資料庫帳號不要有 DROP、管理員權限（9-4 課） |
| **輸入驗證** | 檢查格式（例如學號只能是英數字、長度限制），用**白名單**而不是黑名單 |
| **預存程序** | 參數化的預存程序也能防止注入（但預存程序裡如果又串接字串執行，一樣有漏洞） |
| **使用 ORM 框架** | 例如 Entity Framework、Hibernate、Django ORM，預設使用參數化查詢 |
| **錯誤訊息不要外露** | 不要把資料庫錯誤直接顯示給使用者，攻擊者會利用錯誤訊息推測資料表結構 |
| **WAF**（網頁應用程式防火牆） | 過濾常見的攻擊字串，但只是輔助，不能取代參數化查詢 |

### ❌ 不夠安全的做法

| 做法 | 為什麼不夠 |
|---|---|
| 自己把 `'` 取代成 `''` | 容易漏掉其他情況（例如編碼繞過、數字欄位不需要引號） |
| 黑名單過濾關鍵字（擋 `DROP`、`OR`） | 可以用大小寫混合、註解、編碼等方式繞過；也會誤擋正常輸入 |
| 只在前端（JavaScript）驗證 | 攻擊者可以直接送請求給伺服器，完全繞過前端 |

## 小測驗

1. 防範 SQL Injection 最有效的方法是？
   (A) 使用 HTTPS 加密傳輸
   (B) 使用參數化查詢
   (C) 在前端用 JavaScript 驗證輸入
   (D) 隱藏資料庫的 IP 位址

2. 攻擊者在登入帳號欄輸入 `admin' --`，其目的最可能是？
   (A) 刪除 admin 帳號
   (B) 讓密碼檢查的條件變成註解，以 admin 身分登入
   (C) 新增一個 admin 帳號
   (D) 造成資料庫當機

<details>
<summary>看答案</summary>

1. **(B)**
2. **(B)**
</details>
