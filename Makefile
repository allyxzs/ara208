.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara208 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara208 demo

grafico:
	./bin/ara208 grafico assets/grafico.svg

serve:
	./bin/ara208 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara208 grafico /tmp/ara208-grafico-check.svg
	diff assets/grafico.svg /tmp/ara208-grafico-check.svg
	./bin/ara208 demo > /dev/null
	./bin/ara208 analisar exemplo/apresentacao-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
