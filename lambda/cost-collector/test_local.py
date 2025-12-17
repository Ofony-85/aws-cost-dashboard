import os
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

from lambda_function import lambda_handler

# Test the function
result = lambda_handler({}, {})
print(result)
