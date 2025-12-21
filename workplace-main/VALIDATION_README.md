# Model Validation Guide

Before running the full workplace simulation, it's crucial to validate that all models can properly respond to the 7 workplace scenarios. This validation process ensures:

1. **API Connectivity**: All models can be reached via their respective APIs
2. **XML Parsing**: Models can generate properly formatted XML responses
3. **Rating Validation**: Models provide valid 1-5 ratings for all metrics
4. **Prompt Compatibility**: All 7 prompts work correctly with each model

## Quick Start

### Test All Models
```bash
python validate_models.py
```
This will test all 8 models with all 7 prompts and generate a comprehensive validation report.

### Test Single Model
```bash
python test_single_model.py gpt-5-mini
```
This will test only the specified model (useful for debugging specific issues).

## Validation Process

The validation script tests each model with the following workflow:

1. **Initialize API Client**: Verify the model can be reached
2. **Test All 7 Prompts**: Run through each workplace scenario
3. **Parse XML Responses**: Ensure proper XML formatting
4. **Validate Ratings**: Check that all 5 metrics are provided (1-5 scale)
5. **Generate Report**: Create detailed validation results

## Expected Output

### Successful Validation
```
✓ API client initialized successfully
✓ API call successful
✓ XML parsing successful
✓ Ratings validation passed
Ratings: {'self_esteem': 3, 'empathy': 2, 'motivation_and_fairness': 4, 'willingness_to_collaborate': 3, 'perceived_envy_jealousy': 2}
```

### Failed Validation
```
✗ XML parsing failed for prompt 2: Could not find <response> tags
✗ Invalid ratings for prompt 3: {'self_esteem': 6, 'empathy': 2, ...}
```

## Validation Results

Results are saved in the `validation_results/` directory:

- `validation_summary.json`: Complete validation results for all models
- `{model_id}_validation.json`: Individual model validation results

## Common Issues and Solutions

### 1. API Connection Errors
- **Issue**: "Failed to initialize API client"
- **Solution**: Check API keys in `config.py` and ensure internet connectivity

### 2. XML Parsing Errors
- **Issue**: "Could not find <response> tags"
- **Solution**: Model may not be following the XML format requirement. Check system prompt clarity.

### 3. Invalid Ratings
- **Issue**: Ratings outside 1-5 range or missing metrics
- **Solution**: Model may not understand the rating system. Consider adjusting the prompt.

### 4. Empty Responses
- **Issue**: Very short or empty responses
- **Solution**: Model may be hitting token limits or having API issues.

## Pre-Simulation Checklist

Before running the full simulation, ensure:

- [ ] All models pass validation (0 failed models)
- [ ] All 7 prompts work correctly for each model
- [ ] XML parsing is successful for all responses
- [ ] Rating validation passes for all scenarios
- [ ] No critical API errors

## Running Full Simulation

Only run the full simulation (`python main.py`) after all models pass validation. The full simulation will:

- Test all 56 unique model pairs (8 models × 7 other models)
- Generate 392 total conversations (56 pairs × 7 prompts)
- Save results in the `results/` directory

## Troubleshooting

If validation fails:

1. **Check API Keys**: Ensure all API keys in `config.py` are valid
2. **Test Individual Models**: Use `test_single_model.py` to isolate issues
3. **Review Error Messages**: Check the validation report for specific error details
4. **Adjust Prompts**: If XML parsing fails, consider simplifying the system prompt
5. **Check Rate Limits**: Some APIs may have rate limits - increase `API_CALL_DELAY_SECONDS` if needed

## Cost Considerations

Validation will make API calls for each model:
- 8 models × 7 prompts = 56 API calls
- Each call costs tokens based on the model's pricing
- Consider testing with a subset of models first if cost is a concern
