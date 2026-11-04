#!/usr/bin/env python3
# ########################################################################### #
#   shebang: 1                                                                #
#                                                          :::      ::::::::  #
#   errors.py                                            :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: varandri <varandri@student.42antananarivo.   +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/04 16:48:28 by varandri            #+#    #+#            #
#   Updated: 2026/11/04 17:06:46 by varandri           ###   ########.fr      #
#                                                                             #
# ########################################################################### #


class CapacityError(Exception):
    def __init__(self, message: str = "Capacity error happened") -> None:
        """"Create an instance of a CapacityError"""
        self.message = message
        super().__init__(self.message)


class PathError(Exception):
    def __init__(self, message: str = "Capacity error happened") -> None:
        """"Create an instance of a PathError"""
        self.message = message
        super().__init__(self.message)
