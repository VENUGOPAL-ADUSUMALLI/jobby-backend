from rest_framework.response import Response

class CustomResponse(Response):
    def __init__(self, data=None, message="Success", status_code=200, errors=None, **kwargs):
        response_data = {
            "status": status_code,
            "message": message,
            "errors": errors,
            "data": data,
        }
        super().__init__(response_data, status=status_code, **kwargs)

class ErrorResponse(Response):
    def __init__(self, message="Error", status_code=400, errors=None, **kwargs):
        response_data = {
            "status": status_code,
            "message": message,
            "errors": errors or [],
            "data": None,
        }
        super().__init__(response_data, status=status_code, **kwargs)