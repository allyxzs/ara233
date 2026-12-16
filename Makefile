.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara233 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara233 demo

grafico:
	./bin/ara233 grafico assets/grafico.svg

serve:
	./bin/ara233 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara233 grafico /tmp/grafico-233.svg
	diff assets/grafico.svg /tmp/grafico-233.svg
	./bin/ara233 demo > /dev/null
	./bin/ara233 analisar exemplo/rede-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
