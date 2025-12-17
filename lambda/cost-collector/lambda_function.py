import json
import boto3
import os
from datetime import datetime, timedelta
from decimal import Decimal

# Initialize AWS clients
ce_client = boto3.client('ce')  # Cost Explorer
dynamodb = boto3.resource('dynamodb')
sns_client = boto3.client('sns')

# Environment variables (we'll set these later)
TABLE_NAME = os.environ.get('DYNAMODB_TABLE', 'aws-cost-data')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN', '')

def lambda_handler(event, context):
    """
    Main Lambda function to fetch AWS cost data
    """
    try:
        print("Starting cost collection...")
        
        # Get cost data for last 30 days
        cost_data = get_cost_data()
        
        # Get top 5 expensive services
        top_services = get_top_services()
        
        # Store in DynamoDB
        store_cost_data(cost_data, top_services)
        
        # Send notification if costs are high
        check_cost_threshold(cost_data)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Cost data collected successfully',
                'total_cost': str(cost_data['total_cost']),
                'top_services': top_services
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def get_cost_data():
    """
    Fetch cost data from AWS Cost Explorer
    """
    # Calculate date range (last 30 days)
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    # Format dates as strings
    start = start_date.strftime('%Y-%m-%d')
    end = end_date.strftime('%Y-%m-%d')
    
    print(f"Fetching costs from {start} to {end}")
    
    # Call Cost Explorer API
    response = ce_client.get_cost_and_usage(
        TimePeriod={
            'Start': start,
            'End': end
        },
        Granularity='DAILY',
        Metrics=['UnblendedCost'],
        GroupBy=[
            {
                'Type': 'DIMENSION',
                'Key': 'SERVICE'
            }
        ]
    )
    
    # Process results
    total_cost = 0
    daily_costs = []
    
    for result in response['ResultsByTime']:
        date = result['TimePeriod']['Start']
        day_total = 0
        
        for group in result['Groups']:
            cost = float(group['Metrics']['UnblendedCost']['Amount'])
            day_total += cost
        
        total_cost += day_total
        daily_costs.append({
            'date': date,
            'cost': round(day_total, 2)
        })
    
    return {
        'total_cost': round(total_cost, 2),
        'daily_costs': daily_costs,
        'period_start': start,
        'period_end': end
    }

def get_top_services():
    """
    Get top 5 most expensive services
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    start = start_date.strftime('%Y-%m-%d')
    end = end_date.strftime('%Y-%m-%d')
    
    response = ce_client.get_cost_and_usage(
        TimePeriod={
            'Start': start,
            'End': end
        },
        Granularity='MONTHLY',
        Metrics=['UnblendedCost'],
        GroupBy=[
            {
                'Type': 'DIMENSION',
                'Key': 'SERVICE'
            }
        ]
    )
    
    # Extract service costs
    services = []
    for result in response['ResultsByTime']:
        for group in result['Groups']:
            service_name = group['Keys'][0]
            cost = float(group['Metrics']['UnblendedCost']['Amount'])
            
            if cost > 0:  # Only include services with actual costs
                services.append({
                    'service': service_name,
                    'cost': round(cost, 2)
                })
    
    # Sort by cost and get top 5
    services.sort(key=lambda x: x['cost'], reverse=True)
    return services[:5]

def store_cost_data(cost_data, top_services):
    """
    Store cost data in DynamoDB
    """
    table = dynamodb.Table(TABLE_NAME)
    
    # Convert float to Decimal for DynamoDB
    item = {
        'id': datetime.now().strftime('%Y-%m-%d-%H-%M-%S'),
        'timestamp': datetime.now().isoformat(),
        'total_cost': Decimal(str(cost_data['total_cost'])),
        'period_start': cost_data['period_start'],
        'period_end': cost_data['period_end'],
        'daily_costs': json.dumps(cost_data['daily_costs']),
        'top_services': json.dumps(top_services)
    }
    
    table.put_item(Item=item)
    print(f"Stored data in DynamoDB: {item['id']}")

def check_cost_threshold(cost_data):
    """
    Send notification if costs exceed threshold
    """
    threshold = 50.0  # $50 threshold - adjust as needed
    total_cost = cost_data['total_cost']
    
    if total_cost > threshold and SNS_TOPIC_ARN:
        message = f"""
AWS Cost Alert!

Your AWS spending for the last 30 days has reached ${total_cost:.2f}

This exceeds your threshold of ${threshold:.2f}

Period: {cost_data['period_start']} to {cost_data['period_end']}

Please review your AWS Cost Dashboard for details.
        """
        
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='AWS Cost Alert',
            Message=message
        )
        print(f"Sent cost alert notification. Total: ${total_cost}")
