from app.extraction import extract_booking
import app.extraction
from types import SimpleNamespace
import pytest
import logging
import json
from groq import AuthenticationError, RateLimitError
import httpx
from unittest.mock import Mock

choices = [{'message':{'content':
                                  '{"origin":"Hyderabad","destination":"Frankfurt","cargo_type":"General cargo",'
                                  '"weight_kg":500,"departure_date":"2026-12-15","contains_battery":false,"battery_details":null}'
                                 }
                      }
            ]
extract_test_logger = logging.getLogger("extract_test")
def dict_to_sequence(choices):
  obj = dict()
  for key, value in choices.items():
    if isinstance(value, dict) and key == 'message':
      obj[key] =  dict_to_sequence(value)
    else:
      obj[key] = value
  return SimpleNamespace(**obj)


#1.we make request to groq using .create(), but now we don't want to make a real call
#CLOSURE TO SEND ARGUMENT TO DICT_TO_SEQ FUNC
def get_fake_create(content):
  def fake_create(**kwargs):
    '''
    fake_create intercepts the call to .create() and python puts all the arguments in kwargs 
    of fake_create
    '''
    #verify model name and email
    assert kwargs['model'] == 'openai/gpt-oss-20b'
    assert kwargs['messages'][1]['content'] == 'sample email'
    assert kwargs['response_format']['json_schema']['name'] == 'cargo_booking'
    data = dict_to_sequence(content)
    response = SimpleNamespace(**{'choices':[data]})
    return response
  return fake_create

#VALID JSON
def test_extract_booking_success(monkeypatch):
  fake_create = Mock()
  data = dict_to_sequence(choices[0])
  response = SimpleNamespace(choices=[data])
  fake_create.return_value = response
  monkeypatch.setattr(app.extraction.client.chat.completions, 'create', fake_create)
  result = extract_booking("sample email", extract_test_logger)
  assert result['error'] is None and result['booking_data'] == json.loads(choices[0]['message']['content'])
  assert fake_create.call_count == 1
  assert fake_create.call_args.kwargs['model'] == 'openai/gpt-oss-20b'
  assert fake_create.call_args.kwargs['messages'][1]['content'] == 'sample email'
  assert fake_create.call_args.kwargs['response_format']['json_schema']['name'] == 'cargo_booking'

#INVALID JSON
def test_extract_booking_invalid_json(monkeypatch):
  fake_create = get_fake_create({'message':{'content':'This is not valid JSON'}})
  monkeypatch.setattr(app.extraction.client.chat.completions, 'create', fake_create)
  result = extract_booking("sample email", extract_test_logger)
  assert result['error'] is not None and result['booking_data'] is None

#RAISE API FAILURES

#SEE >help(httpx.response) and help(AutenticationError) to get the args.

http_request = httpx.Request(
    "POST",
    "https://api.groq.com/openai/v1/chat/completions"
)

'''
In httpx.Response menthod signature it is mentioned that request can be None but why
we still need a valid request object?
ANS)
httpx.Response permits request=None.
Groq AuthenticationError needs a real request attached to the response.
'''

#Authentication error
http_response = httpx.Response(status_code=401, request=http_request)
auth_error = AuthenticationError(message="Invalid API key", response=http_response, body=None)

def raise_fake_auth(**kwargs):
  raise auth_error

def test_extract_booking_auth_failure(monkeypatch):
  monkeypatch.setattr(app.extraction.client.chat.completions, 'create', raise_fake_auth)
  result = extract_booking("sample email", extract_test_logger)
  assert result['error'] == "Authentication failed." and result['booking_data'] is None

#Rate limit error
http_response = httpx.Response(status_code=429, request=http_request)
rate_limit_error = RateLimitError(message="Rate limit exceeded", response=http_response, body=None)

def raise_fake_rate_limit(**kwargs):
  raise rate_limit_error

def test_extract_booking_rate_limit_failure(monkeypatch):
  monkeypatch.setattr(app.extraction.client.chat.completions, 'create', raise_fake_rate_limit)
  result = extract_booking("sample email", extract_test_logger)
  assert result['error'] == "Rate limit exceeded." and result['booking_data'] is None

#unexpected error
def raise_unexpected_error(**kwargs):
  raise ValueError("Unexpected problem")

def test_extract_booking_unexpected_error(monkeypatch):
  monkeypatch.setattr(app.extraction.client.chat.completions, 'create', raise_unexpected_error)
  result = extract_booking("sample email", extract_test_logger)
  assert result['error'] == "Unexpected application error." and result['booking_data'] is None