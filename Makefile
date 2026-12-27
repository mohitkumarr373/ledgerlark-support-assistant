.PHONY: test eval eval-claude audit demo api
test:        ; python3 -m unittest discover -s tests
eval:        ; python3 -m assistant eval
eval-claude: ; python3 -m assistant --engine claude eval
audit:       ; python3 -m assistant audit
demo:        ; python3 -m assistant serve
api:         ; uvicorn assistant.api:app --port 8000
