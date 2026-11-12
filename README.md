# WooCommerce Support Sorter

An AI-powered customer support message classification application built with Python, Streamlit and Google's Gemini Decisions API.

The application analyzes customer support messages and automatically classifies them into relevant categories. It also determines whether a message requires human staff review.

## 1. Project Overview

WooCommerce Support Sorter helps organize customer support messages by identifying the main issue in each message.

Instead of manually reading and sorting every customer message, the application uses AI to suggest an appropriate support category and identify messages that need human attention.

## 2. Features

- AI-powered customer message classification.
- Automatic identification of five support categories.
- Human-review requirement detection.
- Category confidence scores.
- Human-review confidence scores.
- Multiple-issue message handling.
- Input validation and error handling.
- Automated 30-message testing suite.
- Streamlit web interface.

## 3. Support Categories

The application supports five categories:

| Category           | Description                                                  |
| ------------------ | ------------------------------------------------------------ |
| Shipping           | Delivery, tracking and missing parcels.                      |
| Returns & Refunds  | Returns, exchanges and refund requests.                      |
| Payment & Checkout | Payment failures, duplicate charges and checkout issues.     |
| Product Question   | Product information, availability, sizes and specifications. |
| Other / Unclear    | Unclear messages or issues outside the other categories.     |

## 4. Technologies Used

- Python
- Streamlit
- Google Gemini Decisions API
- Google GenAI Python SDK
- python-dotenv

## 5. Project Structure

```text
woocommerce-support-sorter/
│
├── app.py
├── gemini_client.py
├── run_tests.py
│
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

### File Descriptions

**app.py**

Contains the Streamlit web interface. Users enter customer messages and view the AI classification results.

**gemini_client.py**

Connects the application to Google's Gemini Decisions API. It handles message classification, confidence scores and human-review decisions.

**run_tests.py**

Contains the automated testing suite with 30 predefined customer support messages.

**requirements.txt**

Contains the Python dependencies and their exact versions.

**.env**

Stores the private Gemini API key.

**.env.example**

Provides an example of the environment variable required to run the application.

**.gitignore**

Prevents private files, virtual environments and unnecessary files from being uploaded to GitHub.

## 6. Prerequisites

Before setting up the project, make sure you have:

1. Python 3.10 or newer.
2. Visual Studio Code or another code editor.
3. Git (for cloning the repository).
4. A Google Gemini API key with access to the required model and API.

## 7. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project directory:

```bash
cd woocommerce-support-sorter
```

### Step 2: Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required Python packages.

### Step 4: Configure the API Key

Create a `.env` file in the project root.

Copy the contents of `.env.example` into it:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your authorized Gemini API key.

Never upload your actual API key to GitHub.

### Step 5: Test the Gemini Connection

Run:

```bash
python gemini_client.py
```

This checks the Gemini API connection and performs a sample classification.

### Step 6: Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## 8. How the Application Works

The application follows this workflow:

1. A user enters a customer support message.
2. Streamlit validates the message.
3. The message is sent to the Gemini Decisions API.
4. Gemini identifies the most appropriate support category.
5. Gemini determines whether human staff review is required.
6. The application receives the classification results.
7. Streamlit displays the suggested category, confidence scores and review decision.

## 9. Human Review Logic

The application recommends human review when:

- The AI identifies a refund request.
- A possible duplicate or incorrect charge is reported.
- The message is unclear.
- Multiple separate issues are mentioned.
- The AI confidence is below the configured threshold.
- An unknown category is returned.

The current confidence thresholds are:

- Category confidence: 70%.
- Review confidence: 70%.
- Review probability: 50%.

Human-review recommendations are intended to assist support staff, not replace their judgment.

## 10. Automated Testing

The project includes a test suite containing 30 predefined customer messages.

Run the tests using:

```bash
python run_tests.py
```

The test suite checks:

- Correct category classification.
- Correct human-review decisions.
- API errors.
- Overall classification accuracy.

### Initial Testing Results

The initial completed test run produced:

| Metric                   | Result |
| ------------------------ | -----: |
| Total test messages      |     30 |
| Correct classifications  |     30 |
| Category accuracy        |   100% |
| Correct review decisions |     30 |
| Review accuracy          |   100% |
| API errors               |      0 |

These results represent the tested sample and do not guarantee identical accuracy on all future customer messages.

Note: Running the test suite sends 30 API requests and uses the configured API quota.

## 11. Security

- Store API keys in environment variables.
- Never commit `.env` to GitHub.
- Keep `.env.example` limited to placeholder values.
- Exclude virtual environments from version control.
- Use authorized API credentials.
- Restrict access to deployed applications to prevent unauthorized API usage.

## 12. Deployment

The application can be deployed using Streamlit Community Cloud.

General deployment process:

1. Upload the project to a GitHub repository.
2. Connect the repository to Streamlit Community Cloud.
3. Select `app.py` as the main application file.
4. Install dependencies using `requirements.txt`.
5. Configure `GEMINI_API_KEY` in Streamlit Secrets.
6. Deploy the application.

For deployment instructions:

https://docs.streamlit.io/deploy/streamlit-community-cloud

Do not expose an application using a shared API key publicly without suitable access and usage protections.

## 13. Future Improvements

Potential future enhancements include:

- WooCommerce API integration.
- Automatic retrieval of customer support messages.
- Message history and database storage.
- Support ticket management.
- Manual category correction.
- Admin dashboard and analytics.
- Exportable classification reports.
- Authentication and role-based access.

## 14. Project Objective

The main objective of WooCommerce Support Sorter is to simplify customer support operations by using AI to classify incoming messages, identify important issues and help support teams prioritize messages requiring human attention.
