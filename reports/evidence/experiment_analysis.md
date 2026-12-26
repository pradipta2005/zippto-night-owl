# ZIPTTO NIGHT OWL
# M4 - Experiment Analysis

## 1. Experiment design

Treatment: free_delivery
Control: control

Analysis follows intention-to-treat.

All assigned customers are included, including customers
who placed zero night orders.

Assigned customers:
- Free delivery: 21,098
- Control: 20,902

Night orders:
- Free delivery: 15,754
- Control: 13,589

## 2. Randomization checks

50:50 sample ratio p-value:
0.338879

City balance p-value:
0.492489

Pre-period balance results:
See experiment_preperiod_balance.csv.

## 3. Conversion

Free delivery:
21.5281%

Control:
21.1750%

Difference:
0.3531 percentage points

95% Newcombe confidence interval:
-0.4308 to 1.1368 percentage points

P-value:
0.37727946

## 4. Night order frequency

Free delivery:
0.7467 orders per assigned user

Control:
0.6501

Relative lift:
14.8550%

95% bootstrap CI for frequency difference:
0.0654 to 0.1266

95% bootstrap CI for relative lift:
9.8353% to 19.9373%

Welch test p-value:
1.660975e-10

## 5. Average order value

Free delivery:
Rs 475.54

Control:
Rs 474.54

Difference:
Rs 0.99

95% customer-cluster bootstrap CI:
Rs -4.08 to Rs 6.00

Customer-level permutation p-value:
0.72913543

AOV is conditional on customers who placed night orders.
It must not be interpreted as an unconditional
intention-to-treat outcome.

## 6. Contribution margin per assigned user

### Fully loaded

Free delivery:
Rs -24.58

Control:
Rs -5.41

Difference:
Rs -19.17

95% bootstrap CI:
Rs -20.56 to Rs -17.84

Welch test p-value:
4.8809926e-174

### Variable contribution

Free delivery:
Rs 27.82

Control:
Rs 40.30

Difference:
Rs -12.48

95% bootstrap CI:
Rs -14.14 to Rs -10.69

Welch test p-value:
5.5027839e-48

Variable contribution is the more direct promotion
economics comparison because it excludes allocated
fixed night-store overhead.

Fully loaded contribution includes allocated store
overhead and is an accounting view of the overall
operating economics.

## 7. Novelty effect

Week 1 treatment/control rate ratio:
1.3657

95% CI:
1.2697 to 1.4691

Week 1 p-value:
5.5467827e-17

Week 8 treatment/control rate ratio:
0.9997

95% CI:
0.9278 to 1.0772

Week 8 p-value:
0.99395633

Week 8 relative to Week 1:
0.7320

95% CI:
0.6684 to 0.8017

Treatment-week interaction p-value:
1.7636549e-11

Model:
Poisson regression with customer-clustered robust
standard errors.

## 8. Statistical limitations

1. AOV is calculated among purchasers and is conditional
   on post-assignment behaviour.

2. Conversion and frequency use the complete assigned
   population.

3. Customer-level resampling is used to account for
   multiple orders from the same customer.

4. The AOV permutation test preserves assigned group sizes.

5. Fully loaded margin incorporates allocated fixed
   store-night costs. Variable margin is separately
   reported for direct promotion economics.

6. The novelty analysis covers eight weeks only.
   Longer-term behaviour requires more observation time.

7. Causal interpretation relies on valid random assignment
   and limited interference between customers.