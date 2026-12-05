"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: middleware.py."""
# Class CorsMiddleware: CorsMiddleware groups related data or behavior for this service.
class CorsMiddleware:
 # Function __init__: __init__ handles part of this module service workflow.
 def __init__(self,get_response):self.get_response=get_response
 # Function __call__: __call__ handles part of this module service workflow.
 def __call__(self,request):
  from django.http import HttpResponse
  if request.method=="OPTIONS":response=HttpResponse(status=204)
  else:response=self.get_response(request)
  response["Access-Control-Allow-Origin"]="http://localhost:18080"
  response["Access-Control-Allow-Credentials"]="true"
  response["Access-Control-Allow-Methods"]="GET, POST, PATCH, DELETE, OPTIONS"
  response["Access-Control-Allow-Headers"]="Authorization, Content-Type"
  return response
