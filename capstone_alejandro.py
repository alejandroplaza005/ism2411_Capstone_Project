# ISM2411 Capstone — [IT Helpdesk] Analysis
# Author: Alejandro Plaza
# Date:   [Submission Date]

# Business Questions \/


# AI Disclosure: AI was used to assist in the understanding and interpreting of my data, all code is my own or grabbed from the skeleton code provided.


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#----- LOAD ------
DATA_FILE = "data/capstone_it_helpdesk.csv" 
df = pd.read_csv(DATA_FILE)   # your dataset's file name
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())


# ── 2. CLEAN ──────────────────────────────────────────────────
# Line Below Standardize column names
df.columns = df.columns.str.lower().str.replace(" ","_")


# ── 2. CLEAN ──────────────────────────────────────────────────

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove exact duplicate records
# Duplicate tickets should not be counted twice
df = df.drop_duplicates()

# Clean and standardize dates
# Invalid entries such as TBD and unknown become missing dates
df["opened_date"] = df["opened_date"].replace(
    ["TBD", "pending", "unknown", "00/00/0000"], pd.NA
)

df["opened_date"] = pd.to_datetime(
    df["opened_date"], format="mixed", errors="coerce"
)

# Fill missing support channels with Unknown
# This preserves tickets with missing channel information
df["channel"] = df["channel"].fillna("Unknown")

# Convert billed amounts into numeric values
# Negative amounts are retained because they represent SLA credits
df["billed_amount"] = (
    df["billed_amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["billed_amount"] = pd.to_numeric(
    df["billed_amount"], errors="coerce"
)

# Standardize category names
df["category"] = df["category"].str.strip().str.title()

# Correct misspelled categories
df["category"] = df["category"].replace({
    "Netwrok": "Network",
    "Hard Ware": "Hardware"
})

# Remove the obvious 9999-hour placeholder
# It is not a realistic resolution time
df.loc[
    df["resolution_hours"] == 9999,
    "resolution_hours"
] = float("nan")

# Leave missing satisfaction ratings blank
# A blank rating means the client skipped the survey

# Printing all the shapes helps me make sure my code is actually being cleaned.
 
print("Clean shape:", df.shape)
print(df.isnull().sum())


# ── DERIVED COLUMNS ────────────────────────────────────────

# Create SLA deadline based on ticket priority
df["sla_deadline"] = 0

df.loc[df["priority"] == "High", "sla_deadline"] = 8
df.loc[df["priority"] == "Critical", "sla_deadline"] = 4

# Check whether the ticket exceeded its SLA deadline
df["sla_breached"] = "Not Applicable"

df.loc[
    (df["priority"] == "High") &
    (df["resolution_hours"] > 8),
    "sla_breached"
] = "Yes"

df.loc[
    (df["priority"] == "Critical") &
    (df["resolution_hours"] > 4),
    "sla_breached"
] = "Yes"

df.loc[
    (df["priority"] == "High") &
    (df["resolution_hours"] <= 8),
    "sla_breached"
] = "No"

df.loc[
    (df["priority"] == "Critical") &
    (df["resolution_hours"] <= 4),
    "sla_breached"
] = "No"

# ── DESCRIPTIVE SUMMARY ─────────
print("\nDescriptive stats (clean):")
print(df.describe())

print("\nTickets by priority:")
print(df.groupby("priority")["ticket_id"].count().sort_values(ascending=False))

print("\nTickets by category:")
print(df.groupby("category")["ticket_id"].count().sort_values(ascending=False))

print("\nAverage resolution hours by priority:")
print(df.groupby("priority")["resolution_hours"].mean().sort_values(ascending=False))


# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which ticket types take longest, and which miss their deadline most?

# Average resolution hours by ticket category
by_category = df.groupby("category")["resolution_hours"].mean().reset_index()

by_category = by_category.sort_values("resolution_hours", ascending=False)

print("\nAverage Resolution Hours by Category:")
print(by_category)


# SLA deadline: High = 8 hours, Critical = 4 hours
df["sla_deadline"] = 0

df.loc[df["priority"] == "High", "sla_deadline"] = 8
df.loc[df["priority"] == "Critical", "sla_deadline"] = 4

# Only include High and Critical tickets with recorded resolution times
sla_tickets = df[
    (df["priority"].isin(["High", "Critical"])) &
    (df["resolution_hours"].notna())
].copy()

# Identify tickets that missed their deadline
sla_tickets["sla_breached"] = (
    sla_tickets["resolution_hours"] > sla_tickets["sla_deadline"]
)

# Calculate percentage of missed deadlines by category
by_sla = sla_tickets.groupby("category")["sla_breached"].mean().reset_index()

by_sla["sla_breached"] = by_sla["sla_breached"] * 100

by_sla = by_sla.sort_values("sla_breached", ascending=False)

print("\nSLA Breach Percentage by Category:")
print(by_sla)


# Chart 1: Average Resolution Time
plt.figure(figsize=(10, 6))
plt.bar(by_category["category"], by_category["resolution_hours"])
plt.title("Average Resolution Time by Ticket Category")
plt.xlabel("Ticket Category")
plt.ylabel("Average Resolution Hours")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/q1_resolution_by_category.png")
plt.show()


# Chart 2: SLA Breach Percentage
plt.figure(figsize=(10, 6))
plt.bar(by_sla["category"], by_sla["sla_breached"])
plt.title("SLA Breach Percentage by Ticket Category")
plt.xlabel("Ticket Category")
plt.ylabel("Percentage of Missed Deadlines")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/q1_sla_breaches_by_category.png")
plt.show()

# These charts show that Security takes to the longest to resolve therefore missing their deadlines most often.


# ── BUSINESS QUESTION  2 ─────────────────────────────────────────
# Are weekends busier or quieter than weekdays?

# Create a day of the week column
df["day_of_week"] = df["opened_date"].dt.day_name()

# Create a weekday/weekend column
df["day_type"] = "Weekday"

df.loc[
    df["day_of_week"].isin(["Saturday", "Sunday"]),
    "day_type"
] = "Weekend"

# Count tickets by day type
by_day_type = df.groupby("day_type")["ticket_id"].count().reset_index()

print("\nTickets by Weekday vs Weekend:")
print(by_day_type)

# Create chart
plt.figure(figsize=(8, 6))
plt.bar(by_day_type["day_type"], by_day_type["ticket_id"], color="#0000FF")
plt.title("Help Desk Tickets: Weekdays vs Weekends")
plt.xlabel("Day Type")
plt.ylabel("Number of Tickets")
plt.tight_layout()
plt.savefig("charts/weekdays_vs_weekends.png")
plt.show()

# This shows that Help Desk Tickets are 4 times more prevalent during the week than on weekends.

# BUSINESS QUESTION 3 -----------------------
# Do customers who submit tickets through email report different
# satisfaction scores than customers who use phone support?

import seaborn as sns

# Filter for Email and Phone tickets
email_phone = df[df["channel"].isin(["Email", "Phone"])]

# Calculate average satisfaction by channel
by_channel = email_phone.groupby("channel")["satisfaction"].mean().reset_index()

print("\nAverage Satisfaction: Email vs Phone")
print(by_channel)

# Create chart using Seaborn
plt.figure(figsize=(8, 6))
sns.barplot(data=by_channel, x="channel", y="satisfaction")

plt.title("Customer Satisfaction: Email vs Phone Support")
plt.xlabel("Support Channel")
plt.ylabel("Average Satisfaction (1-5)")
plt.ylim(0, 5)

plt.tight_layout()
plt.savefig("charts/email_vs_phone_satisfaction.png")
plt.show()
# In this chart, we can see that submissions through email have a marginal difference in satisfaction, not enough to prove a reliable theory though.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("capstone_it_helpdesk.csv", index=False)
print("\nCapstone complete. Clean data saved to data/capstone_it_helpdesk.csv")