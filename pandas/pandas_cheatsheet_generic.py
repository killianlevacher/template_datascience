import pandas as pd
import re
import numpy as np

# =============================================================================
# SAMPLE DATAFRAME CREATION
# =============================================================================
# Create a sample DataFrame with all columns used in examples below
np.random.seed(42)  # For reproducible results

# Sample data
data = {
    # Basic columns
    'name': ['John Smith', 'Jane Doe', 'Dr. Brown', 'Mike Johnson', 'Sarah Wilson', 
             'Tom Davis', 'Lisa Garcia', 'David Lee', 'Emma Taylor', 'Chris Martin'],
    'age': [25, 30, 45, 28, 35, 22, 31, 29, 27, 33],
    'salary': [45000, 60000, 80000, 35000, 55000, 30000, 65000, 48000, 42000, 58000],
    'department': ['IT', 'HR', 'IT', 'Finance', 'HR', 'IT', 'Finance', 'IT', 'HR', 'Finance'],
    'active': [True, True, False, True, True, True, False, True, True, False],
    'status': ['active', 'active', 'inactive', 'pending', 'active', 'active', 'inactive', 'active', 'pending', 'active'],
    
    # String columns for text filtering
    'email': ['john@gmail.com', 'jane@company.com', 'brown@gmail.com', 'mike@yahoo.com', 'sarah@gmail.com',
              'tom@company.com', 'lisa@outlook.com', 'david@gmail.com', 'emma@company.com', 'chris@yahoo.com'],
    'phone': ['123-456-7890', '987-654-3210', '555-123-4567', '111-222-3333', '444-555-6666',
              '777-888-9999', '123-987-4561', '456-789-1234', '789-123-4567', '321-654-9870'],
    'filename': ['data.csv', 'report.xlsx', 'analysis.csv', 'summary.pdf', 'results.csv',
                 'backup.txt', 'export.csv', 'temp.xlsx', 'final.csv', 'draft.doc'],
    
    # Numeric columns for filtering
    'price': [150, 250, 450, 75, 300, 500, 125, 350, 200, 400],
    'quantity': [5, 15, 8, 25, 12, 3, 20, 18, 7, 14],
    'score': [85, 92, 78, 88, 95, 72, 89, 91, 83, 87],
    'discount': [0, 10, 5, 0, 15, 20, 0, 8, 12, 0],
    'experience': [3, 8, 15, 2, 7, 1, 9, 5, 4, 10],
    
    # Categorical columns
    'category': ['A', 'B', 'A', 'C', 'B', 'A', 'C', 'A', 'B', 'C'],
    
    # List column for array operations
    'tags': [['important', 'urgent'], ['routine'], ['important', 'review'], ['urgent', 'follow-up'],
             ['routine', 'important'], ['urgent'], ['review', 'important'], ['routine', 'urgent'],
             ['important', 'follow-up'], ['review', 'routine']],
    'list_column': [['Z23', 'A45'], ['B12'], ['Z23', 'C78'], ['D91'], ['Z23', 'E34'],
                    ['F56'], ['Z23', 'G89'], ['H01'], ['I23'], ['Z23', 'J67']],
    
    # ID columns for pattern matching
    'user_id': ['usr_001', 'usr_002', 'usr_003', 'usr_004', 'usr_005',
                'usr_006', 'usr_007', 'usr_008', 'usr_009', 'usr_010'],
    'order_id': ['ord_101', 'ord_102', 'ord_103', 'ord_104', 'ord_105',
                 'ord_106', 'ord_107', 'ord_108', 'ord_109', 'ord_110']
}


df = pd.DataFrame(data)

####################
# df.loc
####################
# setting row labels
#Note: default row labels are integers [0, 1, 2 etc]
df.index = ['row_A', 'row_B', 'row_C', 'row_D', 'row_E', 'row_F', 'row_G', 'row_H', 'row_I', 'row_J']


####################
# df.loc - LABEL based row & col
####################
# Create DataFrame


# Add value at ROW with row label 2 of column 'Salary' some missing values for null handling examples
# IMPORTANT: if the row label is the index then it's the same thing but this is not necessarily the case
df.loc[2, 'salary'] = np.nan

series1 = df.loc[:, 'salary']
series2 = df['salary']
# Select columns by range
df_range = df.loc[:, "col1":"col4"]  # From col1 to col4 (inclusive)
# Both return the same Series data

df.loc[df['age'] > 30]  # Rows where age > 30
df[df['age'] > 30] # equivalent but .loc version is prefered for chaining purposes
df.loc[df['age'] > 30, 'category'] = 'senior'
df[df['age'] > 30]['category'] # equivalent but .loc version is prefered for chaining purposes

df.loc[0:2, 'name']              # Rows 0-2, only 'name' column
df.loc[1:3, 'salary':'age']      # Rows 1-3, columns from 'salary' to 'age'

df.loc[0:2]                  # Get rows 0, 1, 2 (inclusive)
df.loc[[0, 2, 4]]           # Get specific rows
df.loc[:, ['name', 'age']]   # Get multiple columns

# Modify entire column
df.loc[:, 'salary'] = 50000  # Set all salary values


# Set up different index examples for index-based selection
# Note: 'index_name' in examples refers to INDEX LABELS, not column names


# Example: df_with_string_index.loc["row_0"] would select first row
# Example: df_with_string_index.loc["row_2":"row_5"] would select rows 2-5

# Alternative: You could also load from CSV
# df = pd.read_csv("s3://bucket/path/file.csv")
# =============================================================================
# FILTERING & SELECTION
# =============================================================================

# ========== BASIC COLUMN SELECTION ==========
# Single column (returns Series)
series = df["column_name"]
series = df.column_name  # dot notation (only works if column name is valid Python identifier)

# Multiple columns (returns DataFrame)
df_subset = df[["col1", "col2", "col3", "col4"]]

# Select columns by position
df_first_three = df.iloc[:, :3]  # First 3 columns
df_last_two = df.iloc[:, -2:]    # Last 2 columns



# ========== BASIC ROW SELECTION ==========
# Select rows by position
df_first_10 = df.head(10)
df_last_5 = df.tail(5)



# ========== BOOLEAN FILTERING ==========
# Single condition
df_filtered = df[df["age"] > 25]
df_filtered = df[df["name"] == "John"]
df_filtered = df[df["category"].isin(["A", "B", "C"])]

# Multiple conditions (use & | ~ instead of and/or/not)
df_filtered = df[(df["age"] > 25) & (df["salary"] < 50000)]
# OR statement
df_filtered = df[(df["department"] == "IT") | (df["department"] == "HR")]
# AND statement
df_filtered = df[(df["department"] == "IT") & (df["department"] == "HR")]
# Negation ~
df_filtered = df[~df["status"].isin(["inactive", "pending"])]  # NOT in list

# Complex conditions
df_filtered = df[(df["age"] >= 18) & (df["age"] <= 65) & (df["active"] == True)]




# ========== HANDLING MISSING VALUES ==========
# NOTE: Does NOT return data but only a df with True or False for each cell
df.notna() # returns a DataFrame of the same shape as df, with boolean values (True for non-missing, False for missing) for each cell.
df[df["column"].isna()]


# Drop rows with any null values
df_clean = df.dropna() # returns a DataFrame with all rows containing any missing value removed.
# Drop rows where specific columns have nulls
df_clean = df.dropna(subset=["col1", "col2"])

# ========== STRING FILTERING ==========
# NOTE: .str can only work if values are strings
#  Contains substring
df_filtered = df[df["name"].str.contains("John", na=False)]
df_filtered = df[df["email"].str.contains("@gmail.com", na=False)]

# Starts with / ends with
df_filtered = df[df["name"].str.startswith("Dr")]
df_filtered = df[df["filename"].str.endswith(".csv")]

# Case-insensitive string matching
df_filtered = df[df["name"].str.lower().str.contains("john")]

# Regular expression matching
df_filtered = df[df["phone"].str.match(r"\d{3}-\d{3}-\d{4}")]

# ========== NUMERIC FILTERING ==========
# Range filtering
df_filtered = df[df["price"].between(100, 500)]  # inclusive by default
df_filtered = df[df["score"].between(80, 95, inclusive="neither")]

# Comparison operations
df_filtered = df[df["quantity"] >= 10]
df_filtered = df[df["discount"] != 0]





# ========== DATE/TIME FILTERING ==========
# Convert to datetime first if needed
df["date"] = pd.to_datetime(df["date"])

# Filter by date range
df_filtered = df[df["date"] >= "2023-01-01"]
df_filtered = df[df["date"].between("2023-01-01", "2023-12-31")]
df_filtered = df[df["date"].dt.year == 2023]
df_filtered = df[df["date"].dt.month.isin([6, 7, 8])]  # Summer months


# IGNORE ========== USING QUERY METHOD ==========
# Alternative syntax for filtering (more readable for complex conditions)
df_filtered = df.query("age > 25 and salary < 50000")
df_filtered = df.query("department in ['IT', 'HR']")
df_filtered = df.query("age >= 18 and age <= 65 and active == True")
df_filtered = df.query("name.str.contains('John')", engine='python')



# ========== LIST/ARRAY OPERATIONS ==========
# Boolean indexing with list operations
df_filtered = df.loc[df["list_column"].apply(lambda x: "Z23" in x)]
df_filtered = df[df["list_column"].apply(lambda x: "Z23" in x)]

# Check if any item in list meets condition
df_filtered = df[df["tags"].apply(lambda x: any(tag.startswith("imp") for tag in x))]


# ========== SORTING OPERATIONS ==========
df.sort_values("salary", ascending=False)


# ========== GROUPING OPERATIONS ==========
df_sample = df.groupby("category")

# Chain multiple operations
df_result = (df[df["department"] == "IT"]
             .loc[:, ["name", "salary", "experience"]]
             .sort_values("salary", ascending=False)
             .head(10))

# ========== DROPPING DUPLICATES ==========
df.drop_duplicates()
df.drop_duplicates(subset=["column1", "column2"])

df.drop(columns=['Col1', 'Col2'])

# ========== SAMPLING ==========
# Random sampling
df_sample = df.sample(n=100)  # 100 random rows
df_sample = df.sample(frac=0.1)  # 10% of data
df_sample = df.sample(n=50, random_state=42)  # Reproducible sampling

# Stratified sampling
df_sample = df.groupby("category").apply(lambda x: x.sample(min(10, len(x)))).reset_index(drop=True)
