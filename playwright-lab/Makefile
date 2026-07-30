.PHONY: help check assignment smoke report clean fmt

help:
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n",$$1,$$2}'

check:      ## Verify the VM environment is correctly provisioned
	pytest tests/assignment/test_swisscom.py::test_form_submissions_are_blocked_by_the_harness -v

smoke:      ## Fast confidence check
	pytest tests/assignment/test_swisscom.py::test_form_submissions_are_blocked_by_the_harness -v

assignment: ## Run the assignment submission (serial, per rules of engagement)
	pytest tests/assignment -v -p no:xdist

report:     ## Path to the HTML report
	@echo "file://$(PWD)/reports/report.html"

clean:
	rm -rf reports/ .pytest_cache/ && find . -name __pycache__ -type d -exec rm -rf {} +
