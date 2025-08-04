"""
This module represents the Marketplace.

Computer Systems Architecture Course
Assignment 1
March 2021
"""

from threading import Lock
import unittest
import logging
from logging.handlers import RotatingFileHandler
import time
from tema.product import Tea, Coffee


class Marketplace:
    """
    Class that represents the Marketplace. It's the central part of the implementation.
    The producers and consumers use its methods concurrently.
    """
    def __init__(self, queue_size_per_producer):
        """
        Constructor

        :type queue_size_per_producer: Int
        :param queue_size_per_producer: the maximum size of a queue associated with each producer
        """
        # Logging setup
        self.logger = logging.getLogger('marketplace_logger')
        self.logger.setLevel(logging.INFO)
        self.handler = RotatingFileHandler('marketplace.log', maxBytes=1048576, backupCount=10)

        self.formatter = logging.Formatter('%(asctime)s %(levelname)8s: %(message)s')
        self.handler.setFormatter(self.formatter)
        self.logger.addHandler(self.handler)
        self.formatter.converter = time.gmtime

        # Class setup
        self.queue_size_per_producer = queue_size_per_producer
        self.lock = Lock()

        # ID for the next producer
        self.p_ids = 0

        # ID for the next cart
        self.c_ids = 0

        # key: producer ID, value: the queue asociated with the producer with ID p_id
        self.p_queues = {}

        # key: cart ID, value: [(product, p_id this product belongs to -> needed for
        # remove_from_cart method)]
        self.carts = {}


    def register_producer(self):
        """
        Returns an id for the producer that calls this.
        """
        self.logger.info('Method register_producer called.')
        with self.lock:
            self.p_queues[self.p_ids] = []
            self.p_ids += 1
            self.logger.info('Leaving method register_producer.')
            return self.p_ids - 1


    def publish(self, producer_id, product):
        """
        Adds the product provided by the producer to the marketplace

        :type producer_id: String
        :param producer_id: producer id

        :type product: Product
        :param product: the Product that will be published in the Marketplace

        :returns True or False. If the caller receives False, it should wait and then try again.
        """
        self.logger.info('Method publish called,\
                         args = [producer_id = %s, product = %s]', producer_id, product)
        if len(self.p_queues[producer_id]) >= self.queue_size_per_producer:
            self.logger.info("Leaving method publish, ret = False")
            return False

        # Thread safe
        self.p_queues[producer_id].append(product)
        self.logger.info("Leaving method publish, ret = True")
        return True

    def new_cart(self):
        """
        Creates a new cart for the consumer

        :returns an int representing the cart_id
        """
        self.logger.info("Method new_cart called.")
        with self.lock:
            self.carts[self.c_ids] = []
            self.c_ids += 1
            self.logger.info("Leaving method new_cart.")
            return self.c_ids - 1

    def get_lock(self):
        """
        Assigns a print lock to a consumer
        """
        self.logger.info("Method get_lock called.")
        self.logger.info("Leaving method get_lock.")
        return self.lock

    def add_to_cart(self, cart_id, product):
        """
        Adds a product to the given cart. The method returns

        :type cart_id: Int
        :param cart_id: id cart

        :type product: Product
        :param product: the product to add to cart

        :returns True or False. If the caller receives False, it should wait and then try again
        """
        self.logger.info('Method add_to_cart called,\
                         args = [cart_id = %s, product = %s]', cart_id, product)
        for p_id in self.p_queues.keys():
            if product in self.p_queues[p_id]:
                # Add product to the cart
                self.carts[cart_id].append((product, p_id))
                # Remove product from its producer
                self.p_queues[p_id].remove(product)
                self.logger.info("Leaving method add_to_cart, ret = True")
                return True
        self.logger.info("Leaving method add_to_cart, ret = False")
        return False

    def remove_from_cart(self, cart_id, product):
        """
        Removes a product from cart.

        :type cart_id: Int
        :param cart_id: id cart

        :type product: Product
        :param product: the product to remove from cart
        """
        self.logger.info('Method remove_from_cart called,\
                         args = [cart_id = %s, product = %s]', cart_id, product)
        for tuple in self.carts[cart_id]:
            if product == tuple[0]:
                # Return product to its producer
                self.p_queues[tuple[1]].append(product)
                # Remove product from the cart
                self.carts[cart_id].remove(tuple)
                self.logger.info("Leaving method remove_from_cart.")
                return

    def place_order(self, cart_id):
        """
        Return a list with all the products in the cart.

        :type cart_id: Int
        :param cart_id: id cart
        """
        self.logger.info('Method place_order called, args = [cart_id = %s]', cart_id)
        products = list(map(lambda tuple: tuple[0], self.carts[cart_id]))
        self.carts[cart_id].clear()

        self.logger.info("Leaving method place_order.")
        return products


class TestMarketplace(unittest.TestCase):
    """
    Class that tests the implementation of the Marketplace.
    """
    def setUp(self):
        """
        Sets up the test class with useful fields.
        """
        self.marketplace = Marketplace(5)
        self.products = [Coffee("Brasil", 7, "5.09", "MEDIUM"),
                         Coffee("Indonesia", 1, "5.05", "MEDIUM"),
                         Tea("Wild Cherry", 5, "Black"),
                         Tea("Cactus Fig", 3, "Green")]

    def test_register_producer(self):
        """
        Assigns IDs to 5 producers.
        """
        self.assertEqual(self.marketplace.register_producer(), 0, "Expected producer ID 0.")
        self.assertEqual(self.marketplace.register_producer(), 1, "Expected producer ID 1.")
        self.assertEqual(self.marketplace.register_producer(), 2, "Expected producer ID 2.")
        self.assertEqual(self.marketplace.register_producer(), 3, "Expected producer ID 3.")
        self.assertEqual(self.marketplace.register_producer(), 4, "Expected producer ID 4.")

    def test_publish(self):
        """
        Checks whether producers may or may not publish their products
        with respect to the maximum queue size.
        """
        self.test_register_producer()

        for _ in range(2):
            self.assertTrue(self.marketplace.publish(0, self.products[2]),
                            "Producer 0 couldn't publish 2 products while queue max size is 5.")

        self.marketplace.publish(0, self.products[3])
        self.assertEqual(len(self.marketplace.p_queues[0]), 3,
                         "The queue associated with producer 0 should have size 3.")
        for _ in range(5):
            self.assertTrue(self.marketplace.publish(3, self.products[1]),
                            "Producer 3 couldn't publish 5 products while queue max size is 5.")

        self.assertFalse(self.marketplace.publish(3, self.products[0]),
                         "Producer 3 published the sixth product while his queue was full.")

    def test_new_cart(self):
        """
        Assigns IDs to 5 carts.
        """
        self.assertEqual(self.marketplace.new_cart(), 0, "Expected cart ID 0.")
        self.assertNotEqual(self.marketplace.new_cart(), 2, "Expected cart ID 1.")
        self.assertEqual(self.marketplace.new_cart(), 2, "Expected cart ID 2.")
        self.assertEqual(self.marketplace.new_cart(), 3, "Expected cart ID 3.")

    def test_get_lock(self):
        """
        Makes sure that a consumer will receive a lock.
        """
        self.addTypeEqualityFunc(Lock, self.marketplace.get_lock())
        self.assertIsNotNone(self.marketplace.get_lock(), "Expected a Lock.")

    def test_add_to_cart(self):
        """
        Tests that consumers are able to add products in their assigned cart.
        Makes sure that a certain added item won't be available to other consumers.
        """
        self.test_publish()
        self.test_new_cart()

        self.assertTrue(self.marketplace.add_to_cart(0, self.products[3]),
                        "Cactus Fig tea should be able to be added to cart 0.")
        self.assertTrue(self.products[3] not in self.marketplace.p_queues[0],
                        "Cactus Fig should have been removed from producer 0's queue.")

        self.assertFalse(self.marketplace.add_to_cart(1, self.products[3]),
                         "There's only one Cactus Fig and was already added to cart 0.")


        for _ in range(5):
            self.assertTrue(self.marketplace.add_to_cart(3, self.products[1]),
                            "Indonesia coffee should be able to be added to cart 3.")

        self.assertFalse(self.marketplace.add_to_cart(3, self.products[1]),
                         "Producer 3 ran out of Indonesia coffee.")

    def test_remove_from_cart(self):
        """
        Checks that a product is properly removed from the cart.
        """
        self.test_add_to_cart()

        for _ in range(5):
            self.assertIsNone(self.marketplace.remove_from_cart(3, self.products[1]),
                              "Indonesia coffee should be able to be removed from cart 3.")

        self.assertEqual(len(self.marketplace.carts[3]), 0, "Cart 3 should be empty.")

        self.assertIsNone(self.marketplace.remove_from_cart(0, self.products[3]),
                          "Cactus Fig tea should be able to be removed from cart 0.")

        self.assertNotEqual(len(self.marketplace.carts[0]), 1, "Cart 0 should be empty.")

    def test_place_order(self):
        """
        Checks that the purchased items correspond with the items that were in the cart.
        Makes sure the cart will be emptied after purchase.
        """
        self.test_add_to_cart()

        order_list = self.marketplace.place_order(3)
        self.assertEqual(len(order_list), 5, "Cart 3 should've had 5 items.")

        test_list = [Coffee("Indonesia", 1, "5.05", "MEDIUM")] * 5
        self.assertListEqual(test_list, order_list,
                             "Order list should've had 5x Indonesian Coffee.")

        self.assertNotIn(Tea("Wild Cherry", 5, "Black"), order_list,
                         "Order list shouldn't contain any tea products.")

        self.assertTrue(not self.marketplace.carts[3],
                        "Expected cart 3 to be empty after placing order.")
