"""
This module represents the Consumer.

Computer Systems Architecture Course
Assignment 1
March 2021
"""

from threading import Thread
from time import sleep


class Consumer(Thread):
    """
    Class that represents a consumer.
    """

    def __init__(self, carts, marketplace, retry_wait_time, **kwargs):
        """
        Constructor.

        :type carts: List
        :param carts: a list of add and remove operations

        :type marketplace: Marketplace
        :param marketplace: a reference to the marketplace

        :type retry_wait_time: Time
        :param retry_wait_time: the number of seconds that a producer must wait
        until the Marketplace becomes available

        :type kwargs:
        :param kwargs: other arguments that are passed to the Thread's __init__()
        """
        Thread.__init__(self, **kwargs)
        self.name = kwargs["name"]
        self.carts = carts
        self.marketplace = marketplace
        self.my_cart_id = self.marketplace.new_cart()
        self.lock = self.marketplace.get_lock()
        self.retry_wait_time = retry_wait_time

    def run(self):
        for cart in self.carts:
            for dict in cart:
                type, product, qty = dict.values()

                if type == "add":
                    for _ in range(qty):
                        ret = self.marketplace.add_to_cart(self.my_cart_id, product)
                        while not ret:
                            sleep(self.retry_wait_time)
                            ret = self.marketplace.add_to_cart(self.my_cart_id, product)
                elif type == "remove":
                    for _ in range(qty):
                        self.marketplace.remove_from_cart(self.my_cart_id, product)

        products = self.marketplace.place_order(self.my_cart_id)
        with self.lock:
            for product in products:
                print("{} bought {}".format(self.name, product))
