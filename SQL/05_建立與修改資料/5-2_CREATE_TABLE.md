# 5-2 CREATE TABLE 與資料型態 🎯💼

## 語法

```sql
CREATE TABLE 資料表名稱 (
    欄位名稱1  資料型態  [限制條件],
    欄位名稱2  資料型態  [限制條件],
    ...
);
```

範例：建立一張「讀書筆記」表
```sql
CREATE TABLE my_notes (
    note_id    INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    content    TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);
```

限制條件（`PRIMARY KEY`、`NOT NULL`、`DEFAULT` 等）下一課會詳細說明。

`CREATE TABLE` 本身不會產生查詢結果，執行成功只會建立一張**空的**表。建好後新增一筆只給標題的資料，看看沒給值的欄位變成什麼：

```sql
INSERT INTO my_notes (title) VALUES ('JOIN 筆記');
SELECT * FROM my_notes;
```

| note_id | title | content | created_at |
|---|---|---|---|
| 1 | JOIN 筆記 | NULL | 2026-12-09 17:41:01 |

- `note_id`：`INTEGER PRIMARY KEY` 在 SQLite 會自動編號，從 1 開始
- `content`：沒給值、也沒設 DEFAULT，所以是 NULL
- `created_at`：沒給值，自動填入 DEFAULT 的「執行當下時間」（你執行時會是你自己的時間）

## 常用寫法

| 寫法 | 作用 |
|---|---|
| `CREATE TABLE IF NOT EXISTS t (...)` | 表已存在時不會出錯（跳過） |
| `DROP TABLE IF EXISTS t` | 表不存在時不會出錯 |
| `CREATE TABLE t AS SELECT ...` | 用查詢結果**建立新表並複製資料**（不會複製主鍵、限制條件） |

`IF NOT EXISTS` / `IF EXISTS` 的實際差別（先建好 `my_notes2`，裡面有一筆「JOIN 筆記」）：

| 執行 | 結果 |
|---|---|
| `CREATE TABLE my_notes2 (note_id INTEGER PRIMARY KEY, title TEXT);`（再建一次） | ❌ `table my_notes2 already exists` |
| `CREATE TABLE IF NOT EXISTS my_notes2 (note_id INTEGER PRIMARY KEY, title TEXT, extra TEXT);` | ✅ 沒有錯誤，但**什麼都沒做** |
| 接著 `SELECT * FROM my_notes2;` | 還是原本的 note_id、title 兩欄和那一筆資料，**extra 欄並沒有加上去** |
| `DROP TABLE my_nothing;`（不存在的表） | ❌ `no such table: my_nothing` |
| `DROP TABLE IF EXISTS my_nothing;` | ✅ 沒有錯誤，什麼都沒做 |

⚠️ `IF NOT EXISTS` 只檢查**表名**存不存在，不會比對欄位：表已經存在時，就算新寫的定義不一樣，也會直接跳過。要改結構得用 ALTER TABLE（5-5 課）。
💼 常用在「可以重複執行」的建表腳本：第一次執行建立，之後再執行也不會出錯。

💼 `CREATE TABLE 備份表 AS SELECT * FROM 原表;` 是修改資料前**快速備份**的常用技巧。
（SQL Server 的寫法是 `SELECT * INTO 備份表 FROM 原表;`）

實際執行 `CREATE TABLE my_exams_bak AS SELECT * FROM exams;` 後：

| 檢查項目 | 原表 exams | 備份 my_exams_bak |
|---|---|---|
| 資料筆數 | 5 | 5（資料都複製過來了） |
| exam_id 的定義 | `INTEGER PRIMARY KEY` | `INT`（**主鍵沒了**） |
| year 的定義 | `INTEGER NOT NULL` | `INT`（**NOT NULL 沒了**） |
| wrong_penalty 的定義 | `INTEGER NOT NULL DEFAULT 0` | `INT`（**DEFAULT 也沒了**） |

所以這招只適合「臨時備份資料」，不適合用來建立正式的表。

## 資料型態選擇

### SQLite 的型態（彈性很大）

SQLite 只有 5 種儲存類型：`INTEGER`、`REAL`、`TEXT`、`BLOB`、`NULL`。
而且 SQLite **不會嚴格檢查型態**，在 INTEGER 欄位存文字也不會出錯（除非使用 `STRICT` 資料表）。
這是 SQLite 的特例，其他資料庫都會嚴格檢查。

實際試試看：

```sql
CREATE TABLE my_t (n INTEGER);
INSERT INTO my_t VALUES ('abc'), ('123');
SELECT n, typeof(n) FROM my_t;   -- typeof() 顯示實際存成什麼型態
```

| n | typeof(n) |
|---|---|
| abc | text |
| 123 | integer |

- `'abc'` 存進 INTEGER 欄位**沒有出錯**，原封不動存成文字
- `'123'` 看起來像數字，SQLite 自動轉成整數存放
- 同樣的 INSERT 在 SQL Server、PostgreSQL 會因為 `'abc'` 不是整數而報錯

### 💼 一般資料庫的型態選擇原則

| 資料 | 建議型態 | 原因 |
|---|---|---|
| 編號、數量 | `INT` / `BIGINT` | 資料量可能超過 21 億時用 BIGINT |
| **金額** | **`DECIMAL(p, s)`** | `FLOAT` / `REAL` 有誤差（0.1 + 0.2 ≠ 0.3） |
| 身分證、郵遞區號、電話 | `CHAR` / `VARCHAR` | 雖然是數字，但不會拿來計算，而且可能有開頭的 0 |
| 姓名、標題 | `VARCHAR(n)` / `NVARCHAR(n)` | 長度不固定 |
| 長文章 | `TEXT` / `NVARCHAR(MAX)` | |
| 日期 | `DATE` | 不要用文字存日期（SQLite 例外） |
| 日期時間 | `DATETIME` / `TIMESTAMP` | |
| 是否 | `BOOLEAN` / `BIT` | MySQL 用 `TINYINT(1)` |

在 SQLite 執行 `SELECT 0.1 + 0.2 = 0.3;`，結果是 **0**（不相等）：REAL 是二進位浮點數，0.1 和 0.2 都無法精確表示，相加後和 0.3 差了一點點。金額用這種型態，對帳時就會差幾分錢。

🎯 `DECIMAL(p, s)`：p 是**總位數**，s 是**小數位數**。
`DECIMAL(5, 2)` 可以存 -999.99 ～ 999.99。

## 命名規則（💼 工作慣例）

- 用英文、小寫、底線分隔：`exam_id`、`created_at`（snake_case）
- 避免用保留字當名稱：`order`、`user`、`select`、`group`（真的要用，要加引號）
- 表名用複數或單數，**整個專案統一**就好
- 主鍵常命名為 `id` 或 `表名_id`
- 常見的通用欄位：`created_at`（建立時間）、`updated_at`（更新時間）

## 小測驗

1. 要儲存商品價格（最多到 99999.99），最適合的型態為？
   (A) FLOAT (B) INT (C) DECIMAL(7, 2) (D) VARCHAR(7)

2. 身分證字號最適合使用哪一種型態？
   (A) INT (B) CHAR(10) (C) DECIMAL(10) (D) FLOAT

<details>
<summary>看答案</summary>

1. **(C)**。總共 7 位，小數 2 位
2. **(B)**。固定 10 碼，含英文字母
</details>
