
import json
from collections import Counter
from datetime import date

import pandas as pd
import streamlit as st
from groq import Groq


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Vehicle Fleet Maintenance Advisor",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Vehicle Fleet Maintenance Advisor")
st.write("Smart AI-powered vehicle maintenance monitoring system")


# ==========================================
# 2. GROQ AI CONNECTION
# ==========================================

try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    client = Groq(api_key=GROQ_API_KEY)
except Exception:
    client = None


# ==========================================
# 3. CSV FILE UPLOAD
# ==========================================

st.sidebar.header("📁 Upload Vehicle Records")

uploaded_file = st.sidebar.file_uploader(
    "Upload fleet_service.csv",
    type=["csv"]
)

REQUIRED_COLUMNS = [
    "vehicle_id",
    "vehicle_type",
    "service_date",
    "odometer_km",
    "current_km",
    "service_type",
    "cost"
]

if uploaded_file is not None:
    try:
        original_df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Unable to read the CSV file: {e}")
        st.stop()
else:
    try:
        original_df = pd.read_csv("data/fleet_service.csv")
        st.sidebar.info("Using the default sample dataset.")
    except FileNotFoundError:
        st.error(
            "Sample dataset not found. "
            "Please upload a CSV file."
        )
        st.stop()
    except Exception as e:
        st.error(f"Unable to load the sample dataset: {e}")
        st.stop()


# ==========================================
# 4. DATA VALIDATION
# ==========================================

st.header("📋 Dataset Validation")

missing_columns = [
    column for column in REQUIRED_COLUMNS
    if column not in original_df.columns
]

if missing_columns:
    st.error(
        "The uploaded CSV is missing these required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

if original_df.empty:
    st.error("The uploaded CSV file is empty.")
    st.stop()

if len(original_df) < 100:
    st.warning(
        f"The dataset contains {len(original_df)} rows. "
        "The project assignment requires at least 100 records."
    )

df = original_df.copy()

# Clean vehicle IDs and text columns
df["vehicle_id"] = (
    df["vehicle_id"].fillna("").astype(str).str.strip()
)

df["vehicle_type"] = (
    df["vehicle_type"].fillna("").astype(str).str.strip()
)

df["service_type"] = (
    df["service_type"].fillna("").astype(str).str.strip()
)

# Convert numerical columns
df["odometer_km"] = pd.to_numeric(
    df["odometer_km"], errors="coerce"
)

df["current_km"] = pd.to_numeric(
    df["current_km"], errors="coerce"
)

df["cost"] = pd.to_numeric(
    df["cost"], errors="coerce"
)

# Convert service date
df["service_date"] = pd.to_datetime(
    df["service_date"], errors="coerce"
)

# Identify duplicate vehicle IDs
duplicate_ids = df[
    df["vehicle_id"].duplicated(keep=False)
]["vehicle_id"].tolist()

# Store data errors for each row
df["data_issue"] = ""

for index, vehicle in df.iterrows():

    errors = []

    if not vehicle["vehicle_id"]:
        errors.append("Missing vehicle ID")

    if not vehicle["vehicle_type"]:
        errors.append("Missing vehicle type")

    if not vehicle["service_type"]:
        errors.append("Missing service type")

    if pd.isna(vehicle["service_date"]):
        errors.append("Missing or invalid service history date")

    elif vehicle["service_date"] > pd.Timestamp(date.today()):
        errors.append("Service date is in the future")

    if pd.isna(vehicle["odometer_km"]):
        errors.append("Invalid odometer reading")

    if pd.isna(vehicle["current_km"]):
        errors.append("Invalid current kilometre reading")

    if pd.isna(vehicle["cost"]):
        errors.append("Invalid maintenance cost")

    if (
        pd.notna(vehicle["odometer_km"])
        and vehicle["odometer_km"] < 0
    ):
        errors.append("Negative odometer reading")

    if (
        pd.notna(vehicle["current_km"])
        and vehicle["current_km"] < 0
    ):
        errors.append("Negative current kilometre reading")

    if (
        pd.notna(vehicle["cost"])
        and vehicle["cost"] < 0
    ):
        errors.append("Negative maintenance cost")

    if (
        pd.notna(vehicle["current_km"])
        and pd.notna(vehicle["odometer_km"])
        and vehicle["current_km"] < vehicle["odometer_km"]
    ):
        errors.append(
            "Current odometer is lower than last service odometer"
        )

    if vehicle["vehicle_id"] in duplicate_ids and vehicle["vehicle_id"]:
        errors.append("Duplicate vehicle ID")

    if errors:
        df.at[index, "data_issue"] = "; ".join(errors)


# Separate valid and invalid records
invalid_vehicles = df[df["data_issue"] != ""].copy()
valid_vehicles = df[df["data_issue"] == ""].copy()

st.metric("Total Uploaded Records", len(df))
st.metric("Records Requiring Data Review", len(invalid_vehicles))

if invalid_vehicles.empty:
    st.success("All uploaded vehicle records passed validation.")
else:
    st.warning(
        f"{len(invalid_vehicles)} records have data issues "
        "and will be excluded from maintenance calculations."
    )

    st.subheader("⚠️ Records Requiring Review")

    st.dataframe(
        invalid_vehicles,
        use_container_width=True,
        hide_index=True
    )

if valid_vehicles.empty:
    st.error("No valid vehicle records are available for analysis.")
    st.stop()


# ==========================================
# 5. MAINTENANCE DUE CALCULATION
# ==========================================

df = valid_vehicles.copy()

# Calculate distance travelled since last service
df["distance_travelled"] = (
    df["current_km"] - df["odometer_km"]
)

# Calculate days since last service
today = pd.Timestamp(date.today())

df["days_since_service"] = (
    today - df["service_date"]
).dt.days

# Maintenance is due if either condition is satisfied
df["distance_due"] = (
    df["distance_travelled"] >= 10000
)

df["time_due"] = (
    df["days_since_service"] >= 180
)

df["maintenance_due"] = (
    df["distance_due"] | df["time_due"]
)


# Explain why maintenance is due
def get_due_reason(vehicle):

    reasons = []

    if vehicle["distance_due"]:
        reasons.append(
            f"{vehicle['distance_travelled']:,.0f} km travelled "
            "(10,000 km limit reached)"
        )

    if vehicle["time_due"]:
        reasons.append(
            f"{vehicle['days_since_service']} days since last service "
            "(180-day limit reached)"
        )

    return "; ".join(reasons)


df["due_reason"] = df.apply(get_due_reason, axis=1)

# Separate due and not-due vehicles
due_vehicles = df[df["maintenance_due"]].copy()

not_due_vehicles = df[~df["maintenance_due"]].copy()


# ==========================================
# 6. FLEET OVERVIEW DASHBOARD
# ==========================================

st.divider()
st.header("📊 Fleet Overview")

total_vehicles = len(df)
due_count = len(due_vehicles)
not_due_count = len(not_due_vehicles)
total_cost = df["cost"].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Vehicles", total_vehicles)
col2.metric("Maintenance Due", due_count)
col3.metric("Not Due", not_due_count)
col4.metric("Total Maintenance Cost", f"₹{total_cost:,.0f}")


# ==========================================
# 7. VEHICLE MAINTENANCE RECORDS
# ==========================================

st.divider()
st.header("🚘 Vehicle Maintenance Records")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.subheader("⚠️ Vehicles Due for Maintenance")

if not due_vehicles.empty:

        def highlight_due(row):
          return ["background-color: #ffcccc"] * len(row)

        st.dataframe(
        due_vehicles.style.apply(highlight_due, axis=1),
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("No vehicles are currently due for maintenance.")

st.subheader("✅ Vehicles Not Due")

st.dataframe(
    not_due_vehicles,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 8. MAINTENANCE COST ANALYSIS
# ==========================================

st.divider()
st.header("💰 Maintenance Cost Analysis")

# Cost by vehicle type
vehicle_cost = (
    df.groupby("vehicle_type")["cost"]
    .sum()
    .sort_values(ascending=False)
)

# Cost by service type
service_cost = (
    df.groupby("service_type")["cost"]
    .sum()
    .sort_values(ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Cost by Vehicle Type")
    st.bar_chart(vehicle_cost)

with col2:
    st.subheader("Cost by Service Type")
    st.bar_chart(service_cost)

st.subheader("Cost Summary")

cost_summary = (
    df.groupby("vehicle_type")["cost"]
    .sum()
    .reset_index()
)

cost_summary.columns = [
    "Vehicle Type",
    "Total Maintenance Cost"
]

st.dataframe(
    cost_summary,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 9. GROQ AI CONNECTION TEST
# ==========================================

st.divider()
st.header("🔌 Groq AI Connection Test")

if client is None:

    st.warning(
        "Groq API key is not configured. "
        "Add GROQ_API_KEY to .streamlit/secrets.toml."
    )

elif st.button("Test Groq AI"):

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Explain vehicle maintenance "
                        "in two simple sentences."
                    )
                }
            ],
            temperature=0.3,
            max_completion_tokens=200
        )

        st.success("Groq AI connected successfully!")

        st.write(response.choices[0].message.content)

    except Exception as e:
        st.error(f"Groq connection failed: {e}")


# ==========================================
# 10. AI MAINTENANCE EXPLANATIONS
# ==========================================

st.divider()
st.header("🤖 AI Maintenance Advisor")

st.write(
    "Generate explanations and recommended maintenance "
    "actions for vehicles identified as due."
)

if st.button("Generate AI Maintenance Explanations"):

    if due_vehicles.empty:

        st.success("No vehicles currently require maintenance.")

    elif client is None:

        st.error("Please configure your Groq API key first.")

    else:

        with st.spinner("AI is analysing vehicle records..."):

            for _, vehicle in due_vehicles.iterrows():

                # Prepare the AI prompt for this vehicle
                prompt = f"""
You are a vehicle maintenance advisor.

Analyse the following vehicle record.

Vehicle ID: {vehicle['vehicle_id']}
Vehicle Type: {vehicle['vehicle_type']}
Service Type: {vehicle['service_type']}
Distance Travelled: {vehicle['distance_travelled']} km
Days Since Service: {vehicle['days_since_service']} days
Maintenance Cost: Rs. {vehicle['cost']}
Due Reason: {vehicle['due_reason']}

IMPORTANT MAINTENANCE RULES:

1. Maintenance is due when distance travelled reaches
   10,000 km OR days since service reaches 180 days.
2. These are the only maintenance due rules used by this application.
3. Never invent another distance or time interval.
4. Explain the actual due reason using the supplied vehicle data.
5. Do not claim that the vehicle has a mechanical fault.
6. Give general maintenance recommendations based on the
   supplied service type.
7. Do not change the maintenance due decision.

Explain briefly:

1. Why maintenance is due.
2. What maintenance action is recommended.
3. Why timely maintenance is important.

Use simple language.
"""

                try:

                    response = client.chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.2,
                        max_completion_tokens=300,
                        reasoning_effort="low",
                        include_reasoning=False
                    )

                    explanation = (
                        response.choices[0].message.content
                    )

                    if not explanation:
                        explanation = (
                            "The AI did not return an explanation. "
                            "Please try again."
                        )

                    with st.expander(
                        f"Vehicle {vehicle['vehicle_id']}"
                    ):

                        st.write(explanation)

                except Exception as e:

                    st.error(
                        f"Error analysing "
                        f"{vehicle['vehicle_id']}: {e}"
                    )


# ==========================================
# 11. AI MAINTENANCE COST ANALYSIS
# ==========================================

st.divider()
st.header("🤖 AI Maintenance Cost Insights")

if st.button("Generate AI Cost Analysis"):

    if client is None:

        st.error("Please configure your Groq API key first.")

    else:

        prompt = f"""
You are an expert vehicle fleet cost analyst.

Analyse these actual maintenance expenses.

Total expenditure: Rs. {total_cost}

Cost by vehicle type:
{vehicle_cost.to_string()}

Cost by service type:
{service_cost.to_string()}

Provide:

1. A summary of total expenditure.
2. The vehicle type with the highest total cost.
3. The service type with the highest total cost.
4. Three practical suggestions to manage costs.

Use simple language.
Base conclusions only on the supplied data.
Do not assume that higher total cost means
higher average cost per vehicle.
"""

        with st.spinner("AI is analysing maintenance expenses..."):

            try:

                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    max_completion_tokens=500,
                    reasoning_effort="low",
                    include_reasoning=False
                )

                st.success("AI Cost Analysis Generated!")

                st.write(
                    response.choices[0].message.content
                )

            except Exception as e:

                st.error(f"AI Cost Analysis Error: {e}")


# ==========================================
# 12. AI WEEKLY MAINTENANCE SCHEDULE
# ==========================================

st.divider()
st.header("📅 AI Weekly Maintenance Schedule")

st.write(
    "Generate a seven-day maintenance plan "
    "using actual vehicle records and AI recommendations."
)

if st.button("Generate Weekly Schedule"):

    if due_vehicles.empty:

        st.success("No vehicles are currently due for maintenance.")

    elif client is None:

        st.error("Please configure your Groq API key first.")

    else:

        with st.spinner("AI is preparing the weekly schedule..."):

            try:

                # Get the unique service types
                service_types = sorted(
                    due_vehicles["service_type"].unique().tolist()
                )

                # Ask AI for recommendations by service type
                # Python assigns all vehicle IDs and days

                prompt = f"""
You are a vehicle fleet maintenance advisor.

Give a short, practical maintenance recommendation
for each of these service types:

{json.dumps(service_types)}

Return ONLY a valid JSON object in this format:

{{
    "service_guidance": {{
        "Oil change": "Replace engine oil",
        "Brake": "Inspect the braking system",
        "Tyre": "Inspect tyre condition",
        "General": "Perform a general inspection"
    }},
    "weekly_notes": "Short weekly maintenance summary"
}}

Include every supplied service type.
Keep recommendations short.
Do not invent mechanical faults.
"""

                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.2,
                    max_completion_tokens=1000,
                    reasoning_effort="low",
                    include_reasoning=False,
                    response_format={"type": "json_object"}
                )

                ai_result = response.choices[0].message.content

                ai_data = json.loads(ai_result)

                guidance = ai_data.get(
                    "service_guidance", {}
                )

                weekly_notes = ai_data.get(
                    "weekly_notes",
                    "Maintenance activities are planned across seven days."
                )

                # Default recommendations if AI omits a service type
                default_actions = {
                    "Oil change": "Inspect and replace engine oil as required",
                    "Brake": "Inspect the braking system",
                    "Tyre": "Inspect tyre condition",
                    "General": "Perform a general vehicle inspection"
                }

                # Create seven days using Python
                weekly_schedule = []

                for day_number in range(1, 8):

                    weekly_schedule.append({
                        "day": f"Day {day_number}",
                        "vehicles": []
                    })

                # Sort vehicles using actual due measurements
                sorted_due = due_vehicles.sort_values(
                    by=[
                        "distance_travelled",
                        "days_since_service"
                    ],
                    ascending=False
                ).reset_index(drop=True)

                # Python assigns every vehicle to exactly one day
                for index, vehicle in sorted_due.iterrows():

                    day_index = index % 7

                    # Determine priority using actual due criteria
                    if (
                        vehicle["distance_due"]
                        and vehicle["time_due"]
                    ):
                        priority = "High"
                    else:
                        priority = "Medium"

                    # Get AI recommendation for service type
                    service_type = vehicle["service_type"]

                    recommended_action = guidance.get(
                        service_type,
                        default_actions.get(
                            service_type,
                            "Inspect the vehicle according to its service requirement"
                        )
                    )

                    vehicle_plan = {
                        "vehicle_id": vehicle["vehicle_id"],
                        "vehicle_type": vehicle["vehicle_type"],
                        "service_type": service_type,
                        "priority": priority,
                        "reason": vehicle["due_reason"],
                        "recommended_action": recommended_action
                    }

                    weekly_schedule[day_index]["vehicles"].append(
                        vehicle_plan
                    )

                # Validate vehicle ID matching
                expected_ids = (
                    due_vehicles["vehicle_id"].astype(str).tolist()
                )

                scheduled_ids = []

                for day in weekly_schedule:

                    for vehicle in day["vehicles"]:

                        scheduled_ids.append(
                            str(vehicle["vehicle_id"])
                        )

                expected_counts = Counter(expected_ids)
                scheduled_counts = Counter(scheduled_ids)

                missing_ids = list(
                    (expected_counts - scheduled_counts).elements()
                )

                extra_or_duplicate_ids = list(
                    (scheduled_counts - expected_counts).elements()
                )

                if missing_ids or extra_or_duplicate_ids:

                    st.error(
                        "Schedule validation failed. "
                        "Vehicle IDs do not match the due list."
                    )

                    if missing_ids:
                        st.write("Missing vehicle IDs:", missing_ids)

                    if extra_or_duplicate_ids:
                        st.write(
                            "Extra or duplicate vehicle IDs:",
                            extra_or_duplicate_ids
                        )

                    st.stop()

                # Create final JSON schedule
                schedule = {
                    "weekly_schedule": weekly_schedule,
                    "notes": weekly_notes
                }

                # Display successful result
                st.success(
                    "Weekly schedule generated and validated successfully!"
                )

                st.write(
                    f"Total vehicles scheduled: {len(scheduled_ids)}"
                )

                st.write(
                    "All due vehicle IDs appear exactly once."
                )

                st.subheader("📋 Weekly Maintenance Plan")

                for day in weekly_schedule:

                    with st.expander(day["day"], expanded=True):

                        if day["vehicles"]:

                            st.dataframe(
                                pd.DataFrame(day["vehicles"]),
                                use_container_width=True,
                                hide_index=True
                            )

                        else:

                            st.write(
                                "No vehicles assigned to this day."
                            )

                st.subheader("📝 AI Weekly Summary")

                st.write(weekly_notes)

                # Download JSON schedule
                schedule_file = json.dumps(
                    schedule,
                    indent=4
                )

                st.download_button(
                    label="Download Weekly Schedule (JSON)",
                    data=schedule_file,
                    file_name="weekly_maintenance_schedule.json",
                    mime="application/json"
                )

            except json.JSONDecodeError:

                st.error(
                    "AI returned an invalid JSON response. "
                    "Please try again."
                )

            except Exception as e:

                st.error(
                    f"Schedule generation failed: {e}"
                )


# ==========================================
# 13. APPLICATION FOOTER
# ==========================================

st.divider()

st.success(
    "Vehicle Fleet Maintenance Analysis Completed!"
)

st.caption(
    "AI-39 Vehicle Fleet Maintenance Advisor | "
    "Built using Python, Streamlit, Pandas and Groq AI"
)
