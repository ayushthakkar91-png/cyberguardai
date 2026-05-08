# Cyber Threat Detection System - Architecture & Flow

This document explains the step-by-step flow and the architecture of the Cyber Threat Detection System, broken down into easy-to-understand language.

Think of the system as a **high-tech security checkpoint for a building**. Its job is to figure out if the people (network traffic) trying to enter are regular visitors or intruders.

Here is the exact flow of how it all works:

## 1. The Dashboard (The Control Room)
You start at the **Frontend** (built with Streamlit). This is your command center. From here, you can simulate different scenarios—like a normal user browsing the web, or a hacker trying to overload the system (DDoS attack). 

## 2. Traffic Generation (The Visitor Arrives)
When you click "Run Simulation", the system generates a "network packet" containing **77 specific features** (like how fast the data is moving, the size of the packets, the connection length, etc.). This acts lie a profile for the visitor at the checkpoint.

## 3. The Backend API (The Front Desk)
The dashboard sends this 77-feature profile over to the **Backend API** (built with FastAPI). The API's job is to receive this data and hand it over to the detection engine for analysis.

## 4. The AI Model (The Security Expert)
The API passes the profile to the Machine Learning model (a Random Forest algorithm). This is the "brain" of the operation. It has been trained on thousands of examples of good and bad traffic (using the CICIDS2017 dataset). The AI analyzes the 77 features and makes a decision:
* **"This looks like regular web browsing. (Normal)"**
* OR **"Wait, there are too many massive requests happening way too fast. (DDoS Attack!)"**
It also calculates a confidence score (e.g., 95% sure it's an attack).

## 5. MongoDB (The Logbook)
Once the AI makes its decision, the backend saves all the details into a database called **MongoDB**. This acts as a standard logbook so the system can show you history and statistics on the dashboard charts later.

## 6. Blockchain (The Unbreakable Vault)
To make absolutely sure that no hacker can try to erase their tracks, the system takes the details of the event, creates a unique digital fingerprint (a SHA-256 hash), and saves it onto a local **Blockchain** (Hardhat). Because blockchains are immutable (unchangeable), this acts as permanent, tamper-proof evidence that the event happened.

## 7. The Final Display (Back to You)
Finally, the backend sends the decision back to your dashboard. The screen updates to show you the AI's prediction (e.g., 🚨 THREAT DETECTED), explains *why* the AI made that decision based on the top features, and provides a verification link proving the event was securely logged on the blockchain.

---

### Summary
1. You **simulate traffic** in the frontend.
2. The data goes to the **FastAPI backend**.
3. The **AI Model** checks if it's safe or an attack.
4. The event is naturally saved in a **database**.
5. It is also permanently etched into the **blockchain**.
6. You see the **results and charts** update in real-time.
