import Adyen
from Adyen import settings
import unittest

try:
    from BaseTest import BaseTest
except ImportError:
    from .BaseTest import BaseTest

from Adyen.exceptions import AdyenEndpointInvalidFormat


class TestDetermineUrl(unittest.TestCase):
    adyen = Adyen.Adyen()

    client = adyen.client
    test = BaseTest(adyen)
    client.xapikey = "YourXapikey"
    checkout_url = adyen.checkout.payments_api.baseUrl
    checkout_version = checkout_url.split('/')[-1]
    payment_url = adyen.payment.payments_api.baseUrl
    payment_version = payment_url.split('/')[-1]
    binlookup_url = adyen.binlookup.baseUrl
    management_url = adyen.management.account_merchant_level_api.baseUrl

    def test_checkout_api_url_custom(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url("live", self.checkout_url + "/payments")
        self.assertEqual("https://1797a841fbb37ca7-AdyenDemo-checkout-"
                         f"live.adyenpayments.com/checkout/{self.checkout_version}/payments", url)

    def test_checkout_api_url(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/payments/details")
        self.assertEqual(url, f"{self.checkout_url}/payments/details")

    def test_payments_invalid_platform(self):

        request = {
            'amount': {"value": "100000", "currency": "EUR"},
            "reference": "Your order number",
            'paymentMethod': {
                "type": "scheme",
                "number": "4111111111111111",
                "expiryMonth": "08",
                "expiryYear": "2018",
                "holderName": "John Smith",
                "cvc": "737"
            },
            'merchantAccount': "YourMerchantAccount",
            'returnUrl': "https://your-company.com/..."
        }

        self.client.platform = "live"
        self.client.live_endpoint_prefix = None

        try:
            self.adyen.checkout.payments_api.sessions(request)
        except AdyenEndpointInvalidFormat as error:
            self.assertIsNotNone(error)

    def test_pal_url_live_endpoint_prefix_live_platform(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url(
            "live", self.payment_url + "/payments"
        )
        self.assertEqual(
            url,
            ("https://1797a841fbb37ca7-AdyenDemo-pal-"
             f"live.adyenpayments.com/pal/servlet/Payment/{self.payment_version}/payments")
        )

    def test_pal_url_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url(
            "test", self.payment_url + "/payments"
        )
        self.assertEqual(
            url,
            f"{self.payment_url}/payments")

    def test_pal_url_no_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url(
            "test", self.payment_url + "/payments"
        )
        self.assertEqual(
            url,
            f"{self.payment_url}/payments")

    def test_binlookup_url_no_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url(
            "test", self.binlookup_url + "/get3dsAvailability"
        )
        self.assertEqual(
            url,
            f"{self.binlookup_url}/get3dsAvailability"
        )

    def test_checkout_api_url_orders(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url +
                                                   "/orders")
        self.assertEqual(url, f"{self.checkout_url}/orders")

    def test_checkout_api_url_order_cancel(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/orders/cancel")
        self.assertEqual(url, f"{self.checkout_url}/orders/cancel")

    def test_checkout_api_url_order_payment_methods_balance(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/paymentMethods/balance")
        self.assertEqual(url, f"{self.checkout_url}/paymentMethods/balance")

    def test_checkout_api_url_sessions(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/sessions")
        self.assertEqual(url, f"{self.checkout_url}/sessions")

    def test_management_api_url_companies(self):
        companyId = "YOUR_COMPANY_ID"
        url = self.adyen.client._determine_api_url("test", self.management_url + f'/companies/{companyId}/users')
        self.assertEqual(url, f"{self.management_url}/companies/{companyId}/users")

    def test_pos_mobile_api_url_live(self):
        """Test that POS Mobile API URLs are correctly transformed for live environment"""
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        pos_mobile_url = "https://checkout-test.adyen.com/checkout/possdk/v68/sessions"
        url = self.adyen.client._determine_api_url("live", pos_mobile_url)
        expected_url = "https://1797a841fbb37ca7-AdyenDemo-checkout-live.adyenpayments.com/checkout/possdk/v68/sessions"
        self.assertEqual(url, expected_url)

    def test_pos_mobile_api_url_test(self):
        """Test that POS Mobile API URLs remain unchanged for test environment"""
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        pos_mobile_url = "https://checkout-test.adyen.com/checkout/possdk/v68/sessions"
        url = self.adyen.client._determine_api_url("test", pos_mobile_url)
        self.assertEqual(url, pos_mobile_url)

    def test_comprehensive_endpoint_transformations(self):
        """Test various endpoint transformations with the new URL parsing approach"""
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        
        test_cases = [
            # PAL endpoints
            {
                'test_url': 'https://pal-test.adyen.com/pal/servlet/Payment/v68/payments',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-pal-live.adyenpayments.com/pal/servlet/Payment/v68/payments'
            },
            # Management endpoints
            {
                'test_url': 'https://management-test.adyen.com/v3/companies/123/users',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-management-live.adyenpayments.com/v3/companies/123/users'
            },
            # Balance Platform endpoints
            {
                'test_url': 'https://balanceplatform-api-test.adyen.com/bcl/v2/balanceAccounts',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-balanceplatform-api-live.adyenpayments.com/bcl/v2/balanceAccounts'
            },
            # Legal Entity Management endpoints
            {
                'test_url': 'https://kyc-test.adyen.com/lem/v3/legalEntities',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-kyc-live.adyenpayments.com/lem/v3/legalEntities'
            },
            # Data Protection endpoints
            {
                'test_url': 'https://ca-test.adyen.com/ca/services/DataProtectionService/v1/requestSubjectErasure',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-ca-live.adyenpayments.com/ca/services/DataProtectionService/v1/requestSubjectErasure'
            },
            # Terminal endpoints
            {
                'test_url': 'https://postfmapi-test.adyen.com/postfmapi/terminal/v1/findTerminal',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-postfmapi-live.adyenpayments.com/postfmapi/terminal/v1/findTerminal'
            },
            # Session Authentication (no prefix required)
            {
                'test_url': 'https://test.adyen.com/authe/api/v1/sessions',
                'expected_live': 'https://live.adyen.com/authe/api/v1/sessions'
            },
            # Regular checkout endpoints (should get /checkout/ added)
            {
                'test_url': 'https://checkout-test.adyen.com/v71/payments',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-checkout-live.adyenpayments.com/checkout/v71/payments'
            },
            # POS Mobile (already has /checkout/, should not get duplicated)
            {
                'test_url': 'https://checkout-test.adyen.com/checkout/possdk/v68/sessions',
                'expected_live': 'https://1797a841fbb37ca7-AdyenDemo-checkout-live.adyenpayments.com/checkout/possdk/v68/sessions'
            }
        ]
        
        for test_case in test_cases:
            with self.subTest(test_url=test_case['test_url']):
                result = self.adyen.client._determine_api_url("live", test_case['test_url'])
                self.assertEqual(result, test_case['expected_live'])

    def test_unknown_domain_smart_defaults(self):
        """Test that unknown domains use smart defaults with Adyen's standard pattern"""
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        unknown_url = "https://unknown-test.adyen.com/api/v1/test"
        # With smart defaults, unknown domains follow Adyen's standard pattern
        expected_url = "https://1797a841fbb37ca7-AdyenDemo-unknown-live.adyenpayments.com/api/v1/test"
        result = self.adyen.client._determine_api_url("live", unknown_url)
        self.assertEqual(result, expected_url)

    def test_non_standard_domain_fallback(self):
        """Test fallback for domains that don't follow -test.adyen.com pattern"""
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        non_standard_url = "https://external-test.example.com/api/v1/test"
        # Non-Adyen domains should just replace -test with -live
        expected_url = "https://external-live.example.com/api/v1/test"
        result = self.adyen.client._determine_api_url("live", non_standard_url)
        self.assertEqual(result, expected_url)
