"""
SAISD Database Administrator Performance Task
Author: Syeda Jannatul Boshra
Date: October 26, 2026

Purpose: Extract APA Algebra II data from EDA, merge datasets, 
and pivot into a clean wide-format file for item analysis.
"""

# Step 1:
import pandas as pd

# Loading the assessment records:
df1 = pd.read_csv(
    "Data#1_Assessment_Student_ItemTeks.csv",
    low_memory=False
)

# Keeping the two APA Algebra II assessments I found during EDA:
titles = ["ALGEBRAII1705APA", "ALGEBRAII1705APA - SPANISH"]

algebra = df1[
    (df1["APA_Indicator"] == 1) &
    (df1["Title"].isin(titles))
].copy()

# Keeping the assessment details i will need:
algebra = algebra[
        ["Title", "TestEntryIDcode", "TestIDcode", "Student_ID", "Score"]
]

# Checking the expected assessments:
print(algebra["Title"].value_counts())

# Step 2: Response-file loading and connecting each assessment entry to its answers:

# Loading the student answers from the second data file:
df2 = pd.read_csv(
    "Data#2_Assessment_Response.csv",
    low_memory=False
)

# Keeping only the response details needed for this task:
responses = df2[
    ["TestEntryIDcode", "TestQuestionIdcode", "Response", "Correct"]
]

# Matching each Algebra II assessment entry with its answers:
combined = algebra.merge(
    responses,
    on="TestEntryIDcode",
    how="left",
    validate="one_to_many"
)

# Quick look at the connected records:
print(combined.head())

# Step 3: Identifying which answer belongs to Q1, Q2, - Q28:

# Loading the file that tells us each question's number:
df3 = pd.read_csv(
    "Data#3_Assessment_QuestionID_Crosswalk.csv",
    low_memory=False
)

# We only need these three columns to match the questions:
questions = df3[
    ["TestIDcode", "TestQuestionIdcode", "QuestionNum"]
]

# Adding the question number beside each answer:
combined = combined.merge(
    questions,
    on=["TestIDcode", "TestQuestionIdcode"],
    how="left",
    validate="many_to_one"
)

# Checking a few answers with their question numbers:
print(
    combined[
        ["TestEntryIDcode", "QuestionNum", "Response", "Correct"]
    ].head(10)
)

# Step 4: adding + to correct answers:

# Starting with the answer each student gave:
combined["ItemResponse"] = combined["Response"]

# Adding a + when the answer is marked correct:
correct_answers = (
    (combined["Correct"] == 1) &
    combined["Response"].notna()
)

combined.loc[correct_answers, "ItemResponse"] = (
    combined.loc[correct_answers, "Response"] + "+"
)

# Comparing the original answers with the formatted ones here:
print(
    combined[
        ["QuestionNum", "Response", "Correct", "ItemResponse"]
    ].head(10)
)

# Step 5: Arranging these answers into separate Q1 - Q28 columns:

# Using the rows where we know the question number:
answers = combined.dropna(subset=["QuestionNum"]).copy()
answers["QuestionNum"] = answers["QuestionNum"].astype(int)

# Putting each assessment entry into one row, with its answers across columns:
wide_answers = answers.pivot(
    index="TestEntryIDcode",
    columns="QuestionNum",
    values="ItemResponse"
)

# Keeping questions 1 to 28 in order and giving all of them clear column names:
wide_answers = wide_answers.reindex(columns=range(1, 29))
wide_answers.columns = [f"Q{number}" for number in range(1, 29)]

# Attaching the assessment entry ID to the answers, so we can merge them back with the original assessment details:
# Bring the answers back beside the student's assessment details:
final = algebra.merge(
    wide_answers,
    on="TestEntryIDcode",
    how="left",
    validate="one_to_one"
)

# Final check of the reshaped assessment entries:
print("Original assessment entries:", len(algebra))
print("Entries after reshaping:", len(final))
print(final.head(3))


# Step 6: Adding the test name and the language for each assessment entry, so we can distinguish between the two versions of Algebra II:

# Both assessments are Algebra II, so we can give them the same test name:
final["Test Name"] = "Algebra II"

# Using the title to identify the language of each assessment entry:
languages = {
    "ALGEBRAII1705APA": "Eng",
    "ALGEBRAII1705APA - SPANISH": "Spa"
}
final["Language"] = final["Title"].map(languages)

# Matching the student ID heading shown in the instructions:
final = final.rename(columns={"Student_ID": "Student ID"})

# Keeping the student ID as a string, so it doesn't get misread as a number:
final["Student ID"] = final["Student ID"].astype("Int64").astype("string")

# Arranging the columns in the order requested in the instructions:
question_columns = [f"Q{number}" for number in range(1, 29)]
final = final[
    ["Title", "Test Name", "Language", "Student ID", "Score"]
    + question_columns
]

# Checking the final reshaped assessment layout:
print(final.head(3))
print("Rows and columns:", final.shape)


# Step 7: Checks the total number of correct answers for each assessment entry, and comparing it to the score recorded in the original assessment file:
# Counting correct answers, leaving missing response totals blank:
totals = combined.groupby("TestEntryIDcode")["Correct"].sum(min_count=1)

# Comparing only the entries that have response information:
check = algebra[["TestEntryIDcode", "Score"]].copy()
check["Answer Total"] = check["TestEntryIDcode"].map(totals)
check = check.dropna(subset=["Answer Total"])

print("Score differences:", (check["Score"] != check["Answer Total"]).sum())

# Step 8: Saving the final dataset to a CSV file, without the index column:
final.to_csv("Final.csv", index=False)

print("Saved: Final.csv")