# ☁️ Serverless Multi-Language Text-to-Speech (TTS) Pipeline

![AWS](https://img.shields.io/badge/AWS-%23FF9900.svg?style=for-the-badge&logo=amazon-aws&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Serverless](https://img.shields.io/badge/Serverless-FD5750?style=for-the-badge&logo=serverless&logoColor=white)

An event-driven, 100% serverless architecture that automatically converts uploaded text documents into natural-sounding audio (MP3) using AWS AI services. 

## 🏗️ Architecture Diagram
![Architecture Diagram](./docs/diagrama_arquitectura.png)

## 📖 The Story (STAR Method)

### Situation
As cloud professionals, we need to consume large volumes of technical documentation in both English and Spanish to prepare for interviews and upskill. Reading takes dedicated time that isn't always available.

### Task
Build an automated, zero-maintenance system to convert technical text files into audio formats, allowing for on-the-go learning and multitasking, while keeping operational costs near zero.

### Action
I designed and implemented a decoupled, event-driven architecture:
1. **Amazon S3** triggers an event upon a `.txt` file upload.
2. **Amazon EventBridge** catches the `Object Created` event and routes it to a Lambda function, avoiding continuous polling.
3. **AWS Lambda (Python)** processes the text.
   - *Cost Optimization:* It reads only the first 500 characters and sends them to **Amazon Comprehend** to dynamically detect the language.
   - It routes the text to **Amazon Polly**, selecting the appropriate Neural voice ("Mia" for Spanish, "Ruth" for English) and adjusting the reading speed via SSML tags.
4. The generated MP3 is saved into a destination S3 bucket.
5. **Security:** Implemented strictly scoped IAM Least Privilege policies, moving away from `FullAccess` managed policies. Eliminated hardcoded variables by using Environment Variables for bucket destinations.

### Result
- **Efficiency:** Document processing takes seconds, scaling automatically to zero when idle.
- **Cost:** Operates entirely within the AWS Free Tier ($0/month).
- **Business Value:** Reduced documentation consumption time by allowing auditory learning during other daily activities.

## 🚀 How to Deploy

### Prerequisites
- Two S3 Buckets (Source and Destination).
- IAM Role for Lambda with the provided least-privilege policy (`infrastructure/iam_least_privilege_policy.json`).

### Configuration
Deploy the Lambda function using the code in `src/lambda_function.py`. Ensure you configure the following Environment Variable in the Lambda console:
- `DESTINATION_BUCKET`: The name of your output S3 bucket.

Configure EventBridge using the custom pattern located in `infrastructure/eventbridge_pattern.json`.

## 🛠️ Future Improvements / Roadmap
- **Reliability (DLQ):** Implement an Amazon SQS Dead-Letter Queue attached to EventBridge or Lambda to capture failed invocations (e.g., if the text exceeds Polly's limits) for later reprocessing without data loss.