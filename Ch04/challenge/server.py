"""Write a handler to query logs.
The handler accept the following query parameters:
- offset (default to 0)
- count (default to 100)

    GET /logs?offset=10&count=20

If should use db.query_logs to get the logs and return them as a JSON response in the
following format:
{
    "count": <count>,
    "offset": <offset>,
    "logs": [
        {"level": "INFO", "time": "2024-01-01T00:00:00", "message": "Log message #0000"},
        {"level": "WARNING", "time": "2024-01-01T00:00:12.345000", "message": "Log message #0001"},
        ...
    ]
}

If the HTTP header `Accept` is set to `text/csv`, the handler should return the logs in
CSV format:
    level,time,message
    INFO,2024-01-01T00:00:00,Log message #0000
    WARNING,2024-01-01T00:00:12.345000,Log message #0001
    ...

If no logs matches the query, return a 404 (NOT_FOUND) response.
Don't forget to validate everything.

"""
import csv
from http import HTTPStatus
from io import StringIO
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import db

app = FastAPI()


class NotFoundError(Exception):
    pass


@app.exception_handler(NotFoundError)
async def not_found_error_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=HTTPStatus.NOT_FOUND,
        content={'error': str(exc)}
    )


@app.get('/logs')
def logs(request: Request, offset: int = 0, count: int = 100):
    accepts = request.headers.get('Accept')

    logs = list(db.query_logs(
        offset=offset,
        limit=count
    ))

    if not logs:
        raise NotFoundError()

    if accepts is not None:
        if accepts == 'text/csv':
            return csv_response(logs=logs)
        else:
            raise NotFoundError()

    return logs


def csv_response(logs: list[dict]) -> Response:
    io = StringIO()
    writer = csv.DictWriter(io, fieldnames=['time', 'level', 'message'])
    writer.writeheader()
    writer.writerows(
        {
            'time': log['time'].isoformat(),
            'level': log['level'],
            'message': log['message'],
        }
        for log in logs
    )

    return Response(content=io.getvalue(), media_type='text/csv')
