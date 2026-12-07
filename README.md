# AI-39 Vehicle Fleet Maintenance Advisor

## Project Overview

The Vehicle Fleet Maintenance Advisor is an AI-powered application developed using Python, Streamlit, Pandas and the Groq API.

The application helps fleet managers monitor vehicle maintenance records, identify vehicles that require servicing, understand maintenance expenses and prepare a weekly maintenance schedule.

## Objectives

- Identify vehicles due for maintenance.
- Explain why a vehicle requires maintenance using AI.
- Analyse maintenance costs by vehicle type and service type.
- Generate a weekly maintenance schedule.
- Detect invalid vehicle records.

## Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- OpenAI GPT-OSS 20B model
- Matplotlib

## Dataset

The project uses a sample CSV dataset named `fleet_service.csv`, containing 100 vehicle records.

The dataset includes:

- Vehicle ID
- Vehicle type (Bus, Car and Van)
- Last service date
- Odometer reading at last service
- Current odometer reading
- Service type
- Maintenance cost

The sample dataset is created for project demonstration and testing.

## Maintenance Due Rules

The application uses two maintenance conditions:

1. Distance-based maintenance: A vehicle is due when it has travelled 10,000 km or more since its last service.
2. Time-based maintenance: A vehicle is due when 180 days or more have passed since its last service.

A vehicle is marked as due if either condition is satisfied.

Python and Pandas calculate the maintenance status. The AI does not decide which vehicles are due.

## Main Features

### 1. CSV Upload and Validation
- Upload vehicle records using a CSV file.
- Preview uploaded records.
- Validate required columns and vehicle data.
- Identify invalid records and exclude them from maintenance calculations.

### 2. Maintenance Monitoring
- Identify vehicles due for maintenance.
- Display vehicles that are due and not due.
- Show maintenance information and due reasons.

### 3. AI Maintenance Advisor
- Generate explanations for vehicles due for maintenance.
- Provide general maintenance recommendations based on service type.
- Explain the importance of timely maintenance.

### 4. Maintenance Cost Analysis
- Calculate total maintenance expenditure.
- Analyse expenses by vehicle type.
- Analyse expenses by service type.
- Generate AI-based cost insights.

### 5. Weekly Maintenance Schedule
- Generate a seven-day maintenance schedule.
- Assign due vehicles to the schedule using Python.
- Use AI to provide service recommendations.
- Generate and download the schedule as a JSON file.

## AI Workflow

The application uses the Groq API with the `openai/gpt-oss-20b` model.

AI is used for:
- Vehicle maintenance explanations.
- Maintenance cost insights.
- Service recommendations for the weekly schedule.

Python handles calculations, maintenance due decisions, vehicle selection and schedule validation.

## Running the Application

### Step 1: Install Dependencies

Open the terminal in the project folder and run:

`pip install -r requirements.txt`

### Step 2: Configure Groq API Key

Create a `.streamlit/secrets.toml` file and add your Groq API key:

`GROQ_API_KEY = "your_groq_api_key"`

Never upload your actual API key to GitHub.

### Step 3: Run the Application

Run this command in the VS Code terminal:

`python -m streamlit run app.py`

The application will open in your web browser.

## Testing

The application was tested using 10 test cases.

- Distance-based maintenance test.
- Time-based maintenance test.
- Vehicle below both maintenance limits.
- Vehicle exceeding both limits.
- Tyre service AI explanation.
- Brake service AI explanation.
- Oil change AI explanation.
- General service AI explanation.
- Invalid odometer reading.
- Invalid service date.

**Testing result:** 10 passed, 0 failed.

Detailed results are available in `test-log.md`.

## Prompt Improvement

During testing, the AI initially mentioned an incorrect maintenance interval of 1,000 km.

The maintenance prompt was improved to explicitly specify that the only maintenance due conditions are 10,000 km or 180 days.

After updating the prompt, the AI correctly explained the maintenance conditions in subsequent tests.

## Responsible