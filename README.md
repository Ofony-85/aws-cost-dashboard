# AWS Cost Optimization Dashboard 💰

A serverless dashboard that automatically tracks AWS spending, identifies expensive resources, and provides real-time cost insights.

![Dashboard Preview](https://img.shields.io/badge/status-live-success)

## 🌐 Live Demo

**Dashboard URL:** http://aws-cost-dashboard-ofonime-1765915871.s3-website-us-east-1.amazonaws.com

## 🎯 Features

- ✅ Real-time AWS cost tracking (last 30 days)
- ✅ Service breakdown - identify top 5 expensive services
- ✅ Daily cost trend visualization with Chart.js
- ✅ Automated weekly cost collection via EventBridge
- ✅ Email alerts when costs exceed threshold ($50)
- ✅ 100% serverless - no servers to manage
- ✅ Cost-efficient: ~$5-7/month to monitor unlimited AWS spending

## 🏗️ Architecture
```
EventBridge (Scheduler) → Lambda (Cost Collector) → Cost Explorer API
                              ↓
                        DynamoDB (Cost History)
                              ↓
                        API Gateway ← Lambda (API Handler)
                              ↓
                        S3 Static Website (Frontend)
```

## 💻 Tech Stack

**Backend:**
- AWS Lambda (Python 3.9)
- DynamoDB (NoSQL Database)
- API Gateway (REST API)
- EventBridge (Scheduled Events)
- SNS (Email Notifications)
- Cost Explorer API

**Frontend:**
- HTML5, CSS3, JavaScript
- Chart.js (Data Visualization)
- S3 Static Website Hosting

**Infrastructure:**
- AWS CLI
- IAM Roles & Policies

## 📈 Project Stats

- **AWS Resources:** 12+
- **Lines of Code:** 500+
- **Deployment Time:** 2 weeks
- **Monthly Cost:** $5-7
- **Automation:** 95% reduction in manual cost tracking

## 🚀 Setup Instructions

### Prerequisites
- AWS Account with billing access
- AWS CLI configured
- Python 3.9+

### Quick Start

1. **Clone the repository**
```bash
   git clone https://github.com/Ofony-85/aws-cost-dashboard.git
   cd aws-cost-dashboard
```

2. **Create DynamoDB Table**
```bash
   aws dynamodb create-table \
       --table-name aws-cost-data \
       --attribute-definitions AttributeName=id,AttributeType=S \
       --key-schema AttributeName=id,KeyType=HASH \
       --billing-mode PAY_PER_REQUEST
```

3. **Deploy Lambda Functions**
```bash
   cd lambda/cost-collector
   pip3 install -r requirements.txt -t .
   zip -r lambda-deployment.zip .
   aws lambda create-function \
       --function-name cost-collector \
       --runtime python3.9 \
       --role YOUR-IAM-ROLE-ARN \
       --handler lambda_function.lambda_handler \
       --zip-file fileb://lambda-deployment.zip
```

4. **Configure EventBridge**
```bash
   aws events put-rule \
       --name weekly-cost-collection \
       --schedule-expression "cron(0 9 ? * MON *)"
```

5. **Deploy Frontend**
```bash
   aws s3 sync frontend/ s3://YOUR-BUCKET-NAME/
```

## 📊 Dashboard Features

### Cost Overview Cards
- **Last 30 Days:** Total AWS spending
- **Daily Average:** Average daily cost
- **Top Service:** Most expensive AWS service
- **Last Updated:** Data refresh timestamp

### Daily Cost Trend Chart
- 30-day historical cost visualization
- Interactive line chart with Chart.js
- Hover to see exact daily costs

### Service Breakdown
- Top 5 most expensive AWS services
- Cost per service
- Identify optimization opportunities

## 🔔 Email Notifications

Configure SNS to receive email alerts when costs exceed $50:
```bash
aws sns create-topic --name cost-alerts
aws sns subscribe \
    --topic-arn YOUR-SNS-TOPIC-ARN \
    --protocol email \
    --notification-endpoint your-email@example.com
```

## 🎓 What I Learned

- Serverless architecture design
- AWS service integration (7+ services)
- RESTful API development
- Frontend data visualization
- DevOps automation with EventBridge
- Cost optimization strategies
- IAM security best practices

## 💡 Future Enhancements

- [ ] Cost forecasting with ML
- [ ] Budget recommendations
- [ ] Multi-account support
- [ ] Mobile-responsive design improvements
- [ ] Export to CSV functionality
- [ ] Slack notifications
- [ ] Custom cost thresholds per service

## 🐛 Troubleshooting

**Dashboard shows no data:**
- Check API Gateway CORS settings
- Verify Lambda has Cost Explorer permissions
- Check browser console for errors

**Lambda timeout:**
- Increase timeout in Lambda configuration
- Check CloudWatch Logs for errors

## 📝 License

MIT License - feel free to use this project for learning and portfolio purposes!

## 👤 Author

**Ofonime Offong**
- GitHub: [@Ofony-85](https://github.com/Ofony-85)
- LinkedIn: [Ofonime Offong](https://linkedin.com/in/ofonime-offong-139322a3/)
- Portfolio: [https://ofony-85.github.io/](https://ofony-85.github.io/)

## 🙏 Acknowledgments

- AWS Documentation
- Chart.js Library
- DevOps Community

---

⭐ **If this project helped you, please star it on GitHub!**

**Project Duration:** 2 weeks (Dec 2-16, 2025)
**Status:** ✅ Complete & Production-Ready
