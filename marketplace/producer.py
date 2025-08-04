"""
This module represents the Producer.

Computer Systems Architecture Course
Assignment 1
March 2021
"""
from time import sleep
from threading import Thread


class Producer(Thread):
    """
    Class that represents a producer.
    """

    def __init__(self, products, marketplace, republish_wait_time, **kwargs):
        """
        Constructor.

        @type products: List()
        @param products: a list of products that the producer will produce

        @type marketplace: Marketplace
        @param marketplace: a reference to the marketplace

        @type republish_wait_time: Time
        @param republish_wait_time: the number of seconds that a producer must
        wait until the marketplace becomes available

        @type kwargs:
        @param kwargs: other arguments that are passed to the Thread's __init__()
        """
        Thread.__init__(self, **kwargs)

        self.products = products
        self.marketplace = marketplace
        self.p_id = self.marketplace.register_producer()
        self.republish_wait_time = republish_wait_time


    def run(self):
        while True:
            for product_id, qty, wait_until_next_product in self.products:
                for _ in range(qty):
                    ret = self.marketplace.publish(self.p_id, product_id)
                    sleep(wait_until_next_product) if ret else sleep(self.republish_wait_time)
