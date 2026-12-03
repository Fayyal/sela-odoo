-- remove the Sela Pay access tokens from neutralized (copied) databases
UPDATE payment_provider
   SET sela_access_token = NULL,
       sela_test_access_token = NULL;
