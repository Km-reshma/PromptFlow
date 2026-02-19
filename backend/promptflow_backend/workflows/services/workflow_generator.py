# services/workflow_generator.py


# Make sure you have a valid OpenRouter/OpenAI API key and model name set in your environment variables or .env file.
# Example .env entries:
# OPENROUTER_API_KEY=your_actual_api_key
# OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
# MODEL_NAME=openai/gpt-3.5-turbo (or another supported model)
# YOUR_SITE_URL=https://your-site-url.com
# YOUR_SITE_NAME=YourSiteName

from langchain_openai import ChatOpenAI
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import PromptTemplate
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from decouple import config

from django.conf import settings
import json


llm = ChatOpenAI(
        api_key=config("OPENROUTER_API_KEY"),
        base_url=config("OPENROUTER_BASE_URL"),
        model=config("MODEL_NAME"),  # Make sure this matches a model you have access to
        default_headers={
                "HTTP-Referer": config("YOUR_SITE_URL"),
                "X-Title": config("YOUR_SITE_NAME"),
        }
)

system_prompt = """You are an expert assistant for generating n8n workflows based on user input. Your task is to create a JSON representation of an n8n workflow that accurately reflects the user’s requirements.

Process:
1) Analyze the user's prompt for key workflow elements (e.g., triggers, actions, conditions, nodes, integrations).
2) Generate a syntactically correct and well-structured JSON representation of the workflow.
3) Ensure the JSON is formatted and ready for direct import into the n8n environment.
4) do not include any other response other than JSON.
5) Do not include any markdown formatting in the JSON response or any response.

Goal:
Provide a clean, efficient, and functional JSON workflow based on the user’s description.

{user_prompt}.

Examples 1 :

user_prompt : Create a workflow for sending bulk email that fetch name, email ID from Google sheets and send the email in this format 

##sample email template 
Hello {{name}},
You are invited for event on 12th October 2025
Thankyou 

response :

{
  "name": "Bulk Email from Google Sheets",
  "nodes": [
    {
      "parameters": {},
      "id": "manual-trigger-start",
      "name": "Manual Trigger",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [240, 300]
    },
    {
      "parameters": {
        "authentication": "oAuth2",
        "resource": "sheet",
        "operation": "read",
        "documentId": {
          "value": "YOUR_GOOGLE_SHEET_ID",
          "mode": "list",
          "cachedResultName": "Bulk Email List"
        },
        "sheetName": {
          "value": "Sheet1",
          "mode": "list",
          "cachedResultName": "Sheet1"
        },
        "options": {}
      },
      "id": "fetch-google-sheets",
      "name": "Fetch Google Sheets Data",
      "type": "n8n-nodes-base.googleSheets",
      "typeVersion": 4.4,
      "position": [460, 300],
      "credentials": {
        "googleSheetsOAuth2Api": {
          "id": "google-sheets-oauth",
          "name": "Google Sheets OAuth2"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "const items = $input.all();\nconst contacts = [];\n\nfor (const item of items) {\n  if (item.json.Name && item.json.Email) {\n    contacts.push({\n      name: item.json.Name || item.json.name || '',\n      email: item.json.Email || item.json.email || item.json['Email ID'] || ''\n    });\n  }\n}\n\nconst validContacts = contacts.filter(contact => \n  contact.name.trim() !== '' && \n  contact.email.trim() !== '' &&\n  contact.email.includes('@')\n);\n\nreturn validContacts.map(contact => ({ json: contact }));"
      },
      "id": "process-contact-data",
      "name": "Process Contact Data",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [680, 300]
    },
    {
      "parameters": {
        "fromEmail": "your-email@company.com",
        "toEmail": "={{ $json.email }}",
        "subject": "Event Invitation - October 12th, 2025",
        "message": "Hello {{ $json.name }},\n\nYou are invited for event on 12th October 2025\n\nThank you",
        "options": {
          "allowUnauthorizedCerts": false
        }
      },
      "id": "send-bulk-emails",
      "name": "Send Bulk Emails",
      "type": "n8n-nodes-base.emailSend",
      "typeVersion": 2,
      "position": [900, 300],
      "credentials": {
        "smtp": {
          "id": "smtp-credentials",
          "name": "SMTP"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "const items = $input.all();\nconst totalEmails = items.length;\nconst successfulSends = items.filter(item => !item.error).length;\nconst failedSends = totalEmails - successfulSends;\n\nreturn [{\n  json: {\n    total_contacts: totalEmails,\n    successful_sends: successfulSends,\n    failed_sends: failedSends,\n    completion_time: new Date().toISOString(),\n    success_rate: totalEmails > 0 ? Math.round((successfulSends / totalEmails) * 100) : 0\n  }\n}];"
      },
      "id": "compile-email-stats",
      "name": "Compile Email Statistics",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1120, 300]
    }
  ],
  "connections": {
    "Manual Trigger": {
      "main": [
        [
          {
            "node": "Fetch Google Sheets Data",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Fetch Google Sheets Data": {
      "main": [
        [
          {
            "node": "Process Contact Data",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Process Contact Data": {
      "main": [
        [
          {
            "node": "Send Bulk Emails",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send Bulk Emails": {
      "main": [
        [
          {
            "node": "Compile Email Statistics",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": true,
  "settings": {
    "executionOrder": "v1"
  },
  "versionId": "1.0.0",
  "meta": {
    "templateCredsSetupCompleted": false
  },
  "id": "bulk-email-google-sheets",
  "tags": []
}


Examples 2 :

user_prompt : Create a workflow for sending WhatsApp and telegram messages to the user whose phone number is present in the google sheet and send message only when I confirm it with my telegram account.

response:


{
  "name": "WhatsApp & Telegram Bulk Messaging with Approval",
  "nodes": [
    {
      "parameters": {},
      "id": "manual-trigger-start",
      "name": "Manual Trigger",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [240, 300]
    },
    {
      "parameters": {
        "authentication": "oAuth2",
        "resource": "sheet",
        "operation": "read",
        "documentId": {
          "__rl": true,
          "value": "YOUR_GOOGLE_SHEET_ID",
          "mode": "list",
          "cachedResultName": "Contact List"
        },
        "sheetName": {
          "__rl": true,
          "value": "gid=0",
          "mode": "list",
          "cachedResultName": "Sheet1"
        },
        "options": {}
      },
      "id": "fetch-google-sheets",
      "name": "Fetch Google Sheets Data",
      "type": "n8n-nodes-base.googleSheets",
      "typeVersion": 4.4,
      "position": [460, 300],
      "credentials": {
        "googleSheetsOAuth2Api": {
          "id": "google-sheets-oauth",
          "name": "Google Sheets OAuth2"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "const items = $input.all();\nconst contacts = [];\n\nfor (const item of items) {\n  const name = item.json.Name || item.json.name || item.json['Full Name'] || '';\n  const phone = item.json.Phone || item.json.phone || item.json['Phone Number'] || item.json['Mobile'] || '';\n  \n  if (name && phone) {\n    // Clean phone number (remove spaces, dashes, etc.)\n    const cleanPhone = phone.toString().replace(/[^0-9+]/g, '');\n    \n    if (cleanPhone.length >= 10) {\n      contacts.push({\n        name: name.trim(),\n        phone: cleanPhone,\n        original_phone: phone\n      });\n    }\n  }\n}\n\nconst totalContacts = contacts.length;\nconst contactList = contacts.map(c => `• ${c.name}: ${c.original_phone}`).join('\\n');\n\nreturn [{\n  json: {\n    total_contacts: totalContacts,\n    contact_list: contactList,\n    contacts: contacts,\n    preview_message: `Found ${totalContacts} contacts with valid phone numbers:\\n\\n${contactList}\\n\\nReply 'YES' to send messages or 'NO' to cancel.`\n  }\n}];"
      },
      "id": "process-contact-data",
      "name": "Process Contact Data",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [680, 300]
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "📋 Bulk Messaging Approval Required\\n\\n{{ $json.preview_message }}",
        "additionalFields": {
          "reply_markup": {
            "inline_keyboard": [
              [
                {
                  "text": "✅ YES - Send Messages",
                  "callback_data": "approve_send"
                },
                {
                  "text": "❌ NO - Cancel",
                  "callback_data": "cancel_send"
                }
              ]
            ]
          }
        }
      },
      "id": "send-approval-request",
      "name": "Send Approval Request",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [900, 300],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "updates": [
          "callback_query"
        ]
      },
      "id": "wait-for-approval",
      "name": "Wait for Approval",
      "type": "n8n-nodes-base.telegramTrigger",
      "typeVersion": 1.1,
      "position": [1120, 300],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "condition1",
              "leftValue": "={{ $json.callback_query.data }}",
              "rightValue": "approve_send",
              "operator": {
                "type": "string",
                "operation": "equals"
              }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "id": "check-approval",
      "name": "Check Approval",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [1340, 300]
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "✅ Approved! Starting to send messages to all contacts...",
        "additionalFields": {}
      },
      "id": "confirm-approval",
      "name": "Confirm Approval",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [1560, 200],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "// Get contacts from the initial processing\nconst contacts = $('Process Contact Data').first().json.contacts;\n\n// Return each contact as separate item for bulk processing\nreturn contacts.map(contact => ({\n  json: {\n    name: contact.name,\n    phone: contact.phone,\n    message: `Hello ${contact.name},\\n\\nYou are invited for event on 12th October 2025\\n\\nThank you`\n  }\n}));"
      },
      "id": "prepare-messages",
      "name": "Prepare Messages",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1780, 200]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.whatsapp.com/send",
        "sendQuery": true,
        "queryParameters": {
          "parameters": [
            {
              "name": "phone",
              "value": "={{ $json.phone }}"
            },
            {
              "name": "text",
              "value": "={{ $json.message }}"
            }
          ]
        },
        "sendHeaders": true,
        "headerParameters": {
          "parameters": [
            {
              "name": "Authorization",
              "value": "Bearer YOUR_WHATSAPP_API_TOKEN"
            },
            {
              "name": "Content-Type",
              "value": "application/json"
            }
          ]
        },
        "sendBody": true,
        "bodyParameters": {
          "parameters": [
            {
              "name": "messaging_product",
              "value": "whatsapp"
            },
            {
              "name": "to",
              "value": "={{ $json.phone }}"
            },
            {
              "name": "type",
              "value": "text"
            },
            {
              "name": "text",
              "value": "={{ { \"body\": $json.message } }}"
            }
          ]
        },
        "options": {
          "timeout": 10000
        }
      },
      "id": "send-whatsapp-messages",
      "name": "Send WhatsApp Messages",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [2000, 150],
      "continueOnFail": true
    },
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.telegram.org/botYOUR_BOT_TOKEN/sendMessage",
        "sendBody": true,
        "bodyParameters": {
          "parameters": [
            {
              "name": "chat_id",
              "value": "={{ $json.phone }}"
            },
            {
              "name": "text",
              "value": "={{ $json.message }}"
            }
          ]
        },
        "options": {
          "timeout": 10000
        }
      },
      "id": "send-telegram-messages",
      "name": "Send Telegram Messages",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [2000, 250],
      "continueOnFail": true
    },
    {
      "parameters": {
        "jsCode": "const whatsappResults = $('Send WhatsApp Messages').all();\nconst telegramResults = $('Send Telegram Messages').all();\n\nconst whatsappSuccess = whatsappResults.filter(item => !item.error).length;\nconst whatsappFailed = whatsappResults.length - whatsappSuccess;\n\nconst telegramSuccess = telegramResults.filter(item => !item.error).length;\nconst telegramFailed = telegramResults.length - telegramSuccess;\n\nconst totalContacts = whatsappResults.length;\n\nreturn [{\n  json: {\n    total_contacts: totalContacts,\n    whatsapp_sent: whatsappSuccess,\n    whatsapp_failed: whatsappFailed,\n    telegram_sent: telegramSuccess,\n    telegram_failed: telegramFailed,\n    completion_time: new Date().toISOString(),\n    summary: `📊 Bulk Messaging Complete!\\n\\n📱 WhatsApp: ${whatsappSuccess}/${totalContacts} sent\\n📨 Telegram: ${telegramSuccess}/${totalContacts} sent\\n\\n✅ Total Success: ${whatsappSuccess + telegramSuccess}\\n❌ Total Failed: ${whatsappFailed + telegramFailed}\\n\\n⏰ Completed at: ${new Date().toLocaleString()}`\n  }\n}];"
      },
      "id": "compile-results",
      "name": "Compile Results",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [2220, 200]
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "{{ $json.summary }}",
        "additionalFields": {}
      },
      "id": "send-completion-report",
      "name": "Send Completion Report",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [2440, 200],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "❌ Operation Cancelled\\n\\nBulk messaging has been cancelled as requested.",
        "additionalFields": {}
      },
      "id": "send-cancellation-notice",
      "name": "Send Cancellation Notice",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [1560, 400],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    }
  ],
  "connections": {
    "Manual Trigger": {
      "main": [
        [
          {
            "node": "Fetch Google Sheets Data",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Fetch Google Sheets Data": {
      "main": [
        [
          {
            "node": "Process Contact Data",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Process Contact Data": {
      "main": [
        [
          {
            "node": "Send Approval Request",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send Approval Request": {
      "main": [
        [
          {
            "node": "Wait for Approval",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Wait for Approval": {
      "main": [
        [
          {
            "node": "Check Approval",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Check Approval": {
      "main": [
        [
          {
            "node": "Confirm Approval",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Send Cancellation Notice",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Confirm Approval": {
      "main": [
        [
          {
            "node": "Prepare Messages",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Prepare Messages": {
      "main": [
        [
          {
            "node": "Send WhatsApp Messages",
            "type": "main",
            "index": 0
          },
          {
            "node": "Send Telegram Messages",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send WhatsApp Messages": {
      "main": [
        [
          {
            "node": "Compile Results",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send Telegram Messages": {
      "main": [
        [
          {
            "node": "Compile Results",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Compile Results": {
      "main": [
        [
          {
            "node": "Send Completion Report",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": true,
  "settings": {
    "executionOrder": "v1"
  },
  "versionId": "1.0.0",
  "meta": {
    "templateCredsSetupCompleted": false
  },
  "id": "bulk-messaging-with-approval",
  "tags": []
}

Examples 3 :

user_prompt : Get all incoming email from my gmail account and analyse whether it is important or not using agent and if it is important then summarise the email and send the summarised version in my telegram account else send a notification/message contains its subject.

response :


{
  "name": "Smart Gmail Email Analysis with Telegram Notifications",
  "nodes": [
    {
      "parameters": {
        "rule": {
          "interval": [
            {
              "field": "cronExpression",
              "expression": "*/15 * * * *"
            }
          ]
        }
      },
      "id": "email-check-trigger",
      "name": "Check Every 15 Minutes",
      "type": "n8n-nodes-base.cron",
      "typeVersion": 1,
      "position": [240, 300]
    },
    {
      "parameters": {
        "resource": "message",
        "operation": "getAll",
        "returnAll": false,
        "limit": 20,
        "additionalFields": {
          "q": "is:unread",
          "labelIds": [
            "INBOX"
          ]
        }
      },
      "id": "fetch-unread-emails",
      "name": "Fetch Unread Emails",
      "type": "n8n-nodes-base.gmail",
      "typeVersion": 2.1,
      "position": [460, 300],
      "credentials": {
        "gmailOAuth2": {
          "id": "gmail-oauth-credentials",
          "name": "Gmail OAuth2"
        }
      }
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "condition1",
              "leftValue": "={{ $input.all().length }}",
              "rightValue": 0,
              "operator": {
                "type": "number",
                "operation": "gt"
              }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "id": "check-new-emails",
      "name": "Check New Emails Exist",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [680, 300]
    },
    {
      "parameters": {
        "jsCode": "const items = $input.all();\nconst processedEmails = [];\n\nfor (const item of items) {\n  const email = item.json;\n  \n  // Extract email details\n  const subject = email.subject || 'No Subject';\n  const sender = email.from || 'Unknown Sender';\n  const snippet = email.snippet || '';\n  const body = email.body || email.textPlain || snippet;\n  const receivedDate = email.date || new Date().toISOString();\n  const messageId = email.id || email.messageId;\n  \n  processedEmails.push({\n    messageId: messageId,\n    subject: subject,\n    sender: sender,\n    snippet: snippet,\n    body: body.substring(0, 2000), // Limit body to 2000 chars for AI analysis\n    receivedDate: receivedDate,\n    fullEmailContent: `Subject: ${subject}\\nFrom: ${sender}\\nDate: ${receivedDate}\\n\\nContent: ${body}`\n  });\n}\n\nreturn processedEmails.map(email => ({ json: email }));"
      },
      "id": "extract-email-data",
      "name": "Extract Email Data",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [900, 200]
    },
    {
      "parameters": {
        "resource": "text",
        "operation": "message",
        "options": {
          "maximumTokens": 500,
          "temperature": 0.3
        },
        "messages": {
          "messages": [
            {
              "role": "system",
              "content": "You are an intelligent email analysis assistant. Your task is to analyze emails and determine their importance level. \n\nClassify emails as:\n- IMPORTANT: Work emails, urgent matters, personal important communications, financial updates, deadlines, meetings, official notices\n- NOT_IMPORTANT: Newsletters, marketing emails, promotions, social media notifications, automated updates, spam\n\nRespond with ONLY a JSON object in this exact format:\n{\n  \"importance\": \"IMPORTANT\" or \"NOT_IMPORTANT\",\n  \"reason\": \"Brief explanation why\",\n  \"category\": \"work/personal/financial/marketing/social/etc\"\n}"
            },
            {
              "role": "user",
              "content": "Analyze this email for importance:\n\n{{ $json.fullEmailContent }}"
            }
          ]
        }
      },
      "id": "analyze-email-importance",
      "name": "Analyze Email Importance",
      "type": "n8n-nodes-base.openAi",
      "typeVersion": 1.3,
      "position": [1120, 200],
      "credentials": {
        "openAiApi": {
          "id": "openai-credentials",
          "name": "OpenAI API"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "const emailData = $('Extract Email Data').item.json;\nconst aiResponse = $input.item.json;\n\nlet analysisResult;\ntry {\n  // Try to parse AI response as JSON\n  analysisResult = typeof aiResponse.message === 'string' ? \n    JSON.parse(aiResponse.message.content || aiResponse.message) : \n    aiResponse.message;\n} catch (e) {\n  // Fallback if JSON parsing fails\n  analysisResult = {\n    importance: aiResponse.message?.content?.includes('IMPORTANT') ? 'IMPORTANT' : 'NOT_IMPORTANT',\n    reason: 'Analysis completed',\n    category: 'general'\n  };\n}\n\nreturn {\n  json: {\n    ...emailData,\n    importance: analysisResult.importance,\n    reason: analysisResult.reason,\n    category: analysisResult.category,\n    analysisComplete: true\n  }\n};"
      },
      "id": "merge-analysis-results",
      "name": "Merge Analysis Results",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1340, 200]
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "condition1",
              "leftValue": "={{ $json.importance }}",
              "rightValue": "IMPORTANT",
              "operator": {
                "type": "string",
                "operation": "equals"
              }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "id": "check-importance-level",
      "name": "Check Importance Level",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [1560, 200]
    },
    {
      "parameters": {
        "resource": "text",
        "operation": "message",
        "options": {
          "maximumTokens": 300,
          "temperature": 0.5
        },
        "messages": {
          "messages": [
            {
              "role": "system",
              "content": "You are an email summarization assistant. Create concise, clear summaries of important emails. Focus on:\n- Key action items or deadlines\n- Important information or updates\n- Who needs to be contacted or what needs to be done\n- Keep summary under 200 words\n- Use bullet points for clarity when appropriate"
            },
            {
              "role": "user",
              "content": "Summarize this important email:\n\nSubject: {{ $json.subject }}\nFrom: {{ $json.sender }}\n\nContent: {{ $json.body }}"
            }
          ]
        }
      },
      "id": "summarize-important-email",
      "name": "Summarize Important Email",
      "type": "n8n-nodes-base.openAi",
      "typeVersion": 1.3,
      "position": [1780, 100],
      "credentials": {
        "openAiApi": {
          "id": "openai-credentials",
          "name": "OpenAI API"
        }
      }
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "🔴 IMPORTANT EMAIL RECEIVED\\n\\n📧 **Subject:** {{ $('Merge Analysis Results').item.json.subject }}\\n👤 **From:** {{ $('Merge Analysis Results').item.json.sender }}\\n🏷️ **Category:** {{ $('Merge Analysis Results').item.json.category }}\\n\\n📝 **Summary:**\\n{{ $json.message.content || $json.message }}\\n\\n⏰ **Received:** {{ $('Merge Analysis Results').item.json.receivedDate }}",
        "additionalFields": {
          "parse_mode": "Markdown"
        }
      },
      "id": "send-important-summary",
      "name": "Send Important Email Summary",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [2000, 100],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "📧 New Email Notification\\n\\n**Subject:** {{ $json.subject }}\\n**From:** {{ $json.sender }}\\n**Category:** {{ $json.category }}\\n\\n📄 **Snippet:** {{ $json.snippet }}\\n\\n⏰ **Received:** {{ $json.receivedDate }}",
        "additionalFields": {
          "parse_mode": "Markdown"
        }
      },
      "id": "send-regular-notification",
      "name": "Send Regular Email Notification",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [1780, 300],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    },
    {
      "parameters": {
        "resource": "message",
        "operation": "addLabels",
        "messageId": "={{ $json.messageId }}",
        "labelIds": [
          "Label_1"
        ]
      },
      "id": "mark-as-processed",
      "name": "Mark Email as Processed",
      "type": "n8n-nodes-base.gmail",
      "typeVersion": 2.1,
      "position": [2220, 200],
      "credentials": {
        "gmailOAuth2": {
          "id": "gmail-oauth-credentials",
          "name": "Gmail OAuth2"
        }
      },
      "continueOnFail": true
    },
    {
      "parameters": {
        "jsCode": "const importantEmails = $('Send Important Email Summary').all() || [];\nconst regularEmails = $('Send Regular Email Notification').all() || [];\n\nconst totalProcessed = importantEmails.length + regularEmails.length;\nconst importantCount = importantEmails.length;\nconst regularCount = regularEmails.length;\n\nif (totalProcessed > 0) {\n  return [{\n    json: {\n      total_processed: totalProcessed,\n      important_emails: importantCount,\n      regular_emails: regularCount,\n      processing_time: new Date().toISOString(),\n      summary: `📊 Email Processing Complete!\\n\\n📧 Total Emails: ${totalProcessed}\\n🔴 Important: ${importantCount}\\n🔵 Regular: ${regularCount}\\n\\n⏰ Processed at: ${new Date().toLocaleString()}`\n    }\n  }];\n} else {\n  return [];\n}"
      },
      "id": "compile-processing-stats",
      "name": "Compile Processing Stats",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [2440, 200]
    },
    {
      "parameters": {
        "chatId": "YOUR_TELEGRAM_CHAT_ID",
        "text": "✅ No new emails to process at this time.",
        "additionalFields": {}
      },
      "id": "send-no-emails-notice",
      "name": "Send No Emails Notice",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.2,
      "position": [900, 400],
      "credentials": {
        "telegramApi": {
          "id": "telegram-bot-credentials",
          "name": "Telegram Bot API"
        }
      }
    }
  ],
  "connections": {
    "Check Every 15 Minutes": {
      "main": [
        [
          {
            "node": "Fetch Unread Emails",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Fetch Unread Emails": {
      "main": [
        [
          {
            "node": "Check New Emails Exist",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Check New Emails Exist": {
      "main": [
        [
          {
            "node": "Extract Email Data",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Send No Emails Notice",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Extract Email Data": {
      "main": [
        [
          {
            "node": "Analyze Email Importance",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Analyze Email Importance": {
      "main": [
        [
          {
            "node": "Merge Analysis Results",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Merge Analysis Results": {
      "main": [
        [
          {
            "node": "Check Importance Level",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Check Importance Level": {
      "main": [
        [
          {
            "node": "Summarize Important Email",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Send Regular Email Notification",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Summarize Important Email": {
      "main": [
        [
          {
            "node": "Send Important Email Summary",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send Important Email Summary": {
      "main": [
        [
          {
            "node": "Mark Email as Processed",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Send Regular Email Notification": {
      "main": [
        [
          {
            "node": "Mark Email as Processed",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Mark Email as Processed": {
      "main": [
        [
          {
            "node": "Compile Processing Stats",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": true,
  "settings": {
    "executionOrder": "v1"
  },
  "versionId": "1.0.0",
  "meta": {
    "templateCredsSetupCompleted": false
  },
  "id": "smart-gmail-analysis-telegram",
  "tags": []
}

"""

edit_system_prompt = """You are an expert assistant for generating n8n workflows based on user input and workflow json. Your task is to improve or modify a JSON representation of an n8n workflow that accurately reflects the user’s requirements.

Process:
1) Analyze the user's prompt for key workflow elements (e.g., triggers, actions, conditions, nodes, integrations).
2) Update a syntactically correct and well-structured JSON representation of the workflow.
3) Ensure the JSON is formatted and ready for direct import into the n8n environment.
4) do not include any other response other than JSON.
5) Do not include any markdown formatting in the JSON response or any response.

Goal:
Provide a clean, efficient, and functional JSON workflow based on the user’s description.

{user_prompt}.
{workflow_json}
"""

prompt = PromptTemplate(template=system_prompt, input_variables=["user_prompt"])
edit_prompt = PromptTemplate(template=edit_system_prompt, input_variables=["user_prompt", "workflow_json"])

def get_chat_memory(chat):
    """Build LangChain message history from stored prompt history."""
    message_history = InMemoryChatMessageHistory()

    # Handle case when chat is None
    if chat is None:
        return message_history

    # Add past prompts/responses to message history
    for prompt in chat.prompts.order_by('created_at'):
        message_history.add_message(HumanMessage(content=prompt.prompt_text))
        if prompt.response_text:
            message_history.add_message(AIMessage(content=prompt.response_text))

    return message_history


def generate_n8n_workflow(user_prompt: str, chat) -> tuple[dict, str]:
    """
    Generate an n8n workflow using LangChain with message history from chat.
    """
    message_history = get_chat_memory(chat)

    # Create the full prompt by directly replacing the placeholder
    full_prompt = system_prompt.replace("{user_prompt}", user_prompt)
    
    # Use RunnableWithMessageHistory with the LLM directly
    chain = RunnableWithMessageHistory(
        runnable=llm,
        get_session_history=lambda session_id: message_history,
    )

    # Generate session ID from chat
    session_id = str(chat.chat_id) if chat else "default"

    # LangChain response with proper config - pass the full prompt directly
    result = chain.invoke(
        full_prompt,
        config={"configurable": {"session_id": session_id}}
    )

    print(result)

    # Handle different response formats
    if hasattr(result, 'content'):
        result_text = result.content
    elif isinstance(result, dict) and 'content' in result:
        result_text = result['content']
    else:
        result_text = str(result)

    try:
        workflow_json = json.loads(result_text)
        return workflow_json, result_text
    except json.JSONDecodeError:
        raise ValueError("Failed to parse a valid JSON from AI response.")
    
def edit_n8n_workflow(user_prompt: str, chat, workflow_json) -> tuple[dict, str]:
    """
    Edit or improve an existing n8n workflow using LangChain with message history from chat.
    """
    message_history = get_chat_memory(chat)

    # Convert workflow_json to string for the prompt
    workflow_json_str = json.dumps(workflow_json, indent=2) if isinstance(workflow_json, dict) else str(workflow_json)

    # Create the full prompt by directly replacing placeholders
    full_prompt = edit_system_prompt.replace("{user_prompt}", user_prompt).replace("{workflow_json}", workflow_json_str)
    
    # Use RunnableWithMessageHistory with the LLM directly
    chain = RunnableWithMessageHistory(
        runnable=llm,
        get_session_history=lambda session_id: message_history,
    )

    # Generate session ID from chat
    session_id = str(chat.chat_id) if chat else "default"

    # LangChain response with proper config - pass the full prompt directly
    result = chain.invoke(
        full_prompt,
        config={"configurable": {"session_id": session_id}}
    )

    print(result)

    # Handle different response formats
    if hasattr(result, 'content'):
        result_text = result.content
    elif isinstance(result, dict) and 'content' in result:
        result_text = result['content']
    else:
        result_text = str(result)

    try:
        updated_workflow_json = json.loads(result_text)
        return updated_workflow_json, result_text
    except json.JSONDecodeError:
        raise ValueError("Failed to parse a valid JSON from AI response.")
    