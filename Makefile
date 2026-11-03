# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: varandri <varandri@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/10/15 17:27:32 by varandri          #+#    #+#              #
#    Updated: 2026/11/03 13:55:42 by varandri         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

FLAKE8 = .venv/bin/flake8
MYPY = .venv/bin/mypy

run: install
	@uv run python3 main.py maps/challenger/01*.txt

install:
	@uv sync

debug: install
	@uv run python -m pdb main.py

clean:
	@find . -type d -name "*cache*" | xargs rm -rf

lint:
	@$(FLAKE8) . --exclude "*env*"
	@$(MYPY) . --warn-return-any \
	--warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs \
	--check-untyped-defs

lint-strict: install
	@$(FLAKE8) . --exclude "*env*"
	@$(MYPY)  . --strict

.PHONY: run install clean lint lint-strict