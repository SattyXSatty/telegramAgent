# Google Workspace Usage Examples

Examples of how to use Google Sheets and Gmail integration with Cortex-R.

## Important Notes

### 1. Be Explicit in Your Queries

The agent works best when you're clear about what you want:

✅ **Good queries:**
- "Calculate 3 + 4, create a Google Sheet with the result, and email it to user@example.com"
- "Find the price of X, put it in a Google Sheet, and send it to team@example.com"
- "Search for information about Y, create a sheet with the findings, and email it to john@example.com"

❌ **Vague queries:**
- "Send 3 + 4 to user@example.com" (unclear if you want email or sheet)
- "Email the result" (which result? to whom?)

### 2. Multi-Step Tasks

For tasks that require multiple steps (calculate + create sheet + email), the agent needs:
- Clear indication of all steps
- Email address
- What data to include

## Example Queries

### 1. Simple Math + Sheet + Email

**Query:**
```
Calculate the sum of 3 and 4, create a Google Sheet with the result, and email it to satyendra@xplorazzi.com
```

**What happens:**
1. Agent calculates: 3 + 4 = 7
2. Creates Google Sheet with:
   | Question | Answer |
   |----------|--------|
   | 3 + 4    | 7      |
3. Emails sheet link to satyendra@xplorazzi.com

**Expected response:**
```
💡 I calculated 3 + 4 = 7, created a Google Sheet with the result, and emailed it to satyendra@xplorazzi.com
```

### 2. Document Search + Sheet + Email

**Query:**
```
Find the price of Anmol Singh's DLF apartment, create a Google Sheet with the information, and email it to team@example.com
```

**What happens:**
1. Searches documents for price
2. Finds: Rs. 42.94 Crore
3. Creates sheet with the information
4. Emails to team@example.com

### 3. Multiple Calculations + Sheet

**Query:**
```
Calculate 5 + 3, 10 * 2, and the square root of 64, put all results in a Google Sheet, and email it to john@example.com
```

**What happens:**
1. Calculates each: 8, 20, 8
2. Creates sheet with all results
3. Emails to john@example.com

### 4. Just Create Sheet (No Email)

**Query:**
```
Create a Google Sheet titled "My Results" with columns Name and Value, and add Test and 123 in the first row
```

**What happens:**
1. Creates Google Sheet
2. Returns sheet URL
3. No email sent

### 5. Just Send Email (No Sheet)

**Query:**
```
Send an email to user@example.com with subject "Hello" and body "This is a test message"
```

**What happens:**
1. Sends email via Gmail
2. No sheet created

## Query Templates

### Template 1: Calculate + Sheet + Email
```
Calculate [expression], create a Google Sheet with the result, and email it to [email]
```

### Template 2: Search + Sheet + Email
```
Find [information], create a Google Sheet with the findings, and email it to [email]
```

### Template 3: Multiple Items + Sheet + Email
```
[Do task 1], [do task 2], put all results in a Google Sheet, and email it to [email]
```

### Template 4: Custom Subject and Body
```
Calculate [expression], create a Google Sheet, and email it to [email] with subject "[subject]" and body "[body]"
```

## Troubleshooting Queries

### Issue: Agent Only Calculates, Doesn't Create Sheet

**Problem Query:**
```
Send the sum of 3 and 4 to user@example.com
```

**Why it fails:**
- "Send" is ambiguous (email? sheet? both?)
- Doesn't explicitly mention "Google Sheet"

**Fixed Query:**
```
Calculate the sum of 3 and 4, create a Google Sheet with the result, and email it to user@example.com
```

### Issue: Agent Creates Sheet But Doesn't Email

**Problem Query:**
```
Put 3 + 4 in a Google Sheet for user@example.com
```

**Why it fails:**
- "for" is ambiguous
- Doesn't explicitly say "email"

**Fixed Query:**
```
Calculate 3 + 4, create a Google Sheet with the result, and email it to user@example.com
```

### Issue: Agent Returns Answer But Does Nothing Else

**Problem Query:**
```
What is 3 + 4? Send it to user@example.com
```

**Why it fails:**
- Two separate sentences
- Agent might treat as two separate tasks

**Fixed Query:**
```
Calculate 3 + 4, create a Google Sheet with the result, and email it to user@example.com
```

## Best Practices

### 1. Use Complete Sentences

✅ Good:
```
Calculate 5 + 3, create a Google Sheet with the result, and email it to user@example.com
```

❌ Bad:
```
5+3 sheet email user@example.com
```

### 2. Be Explicit About Each Step

✅ Good:
```
Find the price, create a sheet, and email it
```

❌ Bad:
```
Find the price and send it
```

### 3. Include All Required Information

For create_sheet_and_email, you need:
- ✅ What data to include
- ✅ Email address
- ✅ (Optional) Subject and body

### 4. Use Keywords

Keywords that trigger Google tools:
- "create a Google Sheet"
- "put in a sheet"
- "email it to"
- "send to"
- "share with"

## Advanced Examples

### Custom Email Subject and Body

**Query:**
```
Calculate 10 * 5, create a Google Sheet with the result, and email it to manager@example.com with subject "Monthly Calculation" and body "Dear Manager, Please find the calculation results attached. Best regards, Cortex-R"
```

### Multiple Recipients (Sequential)

**Query:**
```
Calculate 7 + 3, create a Google Sheet with the result, email it to user1@example.com, and then email the same sheet to user2@example.com
```

Note: Currently, you need to send separate emails. The agent will create one sheet and can email it multiple times.

### Complex Data

**Query:**
```
Search for information about Gensol and Go-Auto, create a Google Sheet with the findings including company names, relationship, and key details, and email it to research@example.com
```

## Testing Your Setup

### Test 1: Simple Calculation
```
Calculate 2 + 2, create a Google Sheet with the result, and email it to your-email@example.com
```

Expected: Sheet with "2 + 2 = 4" emailed to you

### Test 2: Document Search
```
Find information about [something in your documents], create a sheet with the findings, and email it to your-email@example.com
```

Expected: Sheet with search results emailed to you

### Test 3: Just Sheet
```
Create a Google Sheet titled "Test" with data: Name, Value, Test, 123
```

Expected: Sheet created, URL returned

### Test 4: Just Email
```
Send an email to your-email@example.com with subject "Test" and body "This is a test"
```

Expected: Email received

## Common Patterns

### Pattern 1: Calculate → Sheet → Email
```
Calculate [X], create sheet, email to [Y]
```

### Pattern 2: Search → Sheet → Email
```
Find [X], create sheet, email to [Y]
```

### Pattern 3: Multiple Operations → Sheet → Email
```
Do [A], do [B], do [C], create sheet with all results, email to [Y]
```

## After Restart

Remember to restart SSE server after making changes:

```bash
# Press Ctrl+C in SSE terminal
source .venv/bin/activate
uv run cortex-sse
```

Then test with a query!

---

**Need help?** See [GOOGLE_WORKSPACE_SETUP.md](GOOGLE_WORKSPACE_SETUP.md) for setup instructions.
