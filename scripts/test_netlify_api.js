const api = require('../netlify/functions/api.js');

async function test() {
  console.log('--- Testing Netlify Serverless Function Handler ---');

  // Test 1: Health
  let res = await api.handler({ path: '/api/health', httpMethod: 'GET' }, {});
  console.log('Test 1 (Health):', res.statusCode === 200 ? '✅ PASSED' : '❌ FAILED', res.body);

  // Test 2: Calculate 2500 sq ft villa
  res = await api.handler({
    path: '/api/calculate',
    httpMethod: 'POST',
    body: JSON.stringify({ area: 2500, floors: 1, house_type: 'Villa' })
  }, {});
  const calcData = JSON.parse(res.body);
  console.log('Test 2 (Calculate):', res.statusCode === 200 ? '✅ PASSED' : '❌ FAILED');
  console.log('   Cement Bags:', calcData.materials?.Cement?.quantity, '(Expected: 1200 Bags)');
  console.log('   Total Cost: $' + calcData.total_cost?.toLocaleString());

  // Test 3: Chat "How many cement bags for 2500 sq ft villa?"
  res = await api.handler({
    path: '/api/chat',
    httpMethod: 'POST',
    headers: {},
    body: JSON.stringify({
      message: 'How many cement bags for 2500 sq ft villa?',
      history: [],
      project_context: ''
    })
  }, {});
  const chatData = JSON.parse(res.body);
  console.log('Test 3 (Chat):', res.statusCode === 200 ? '✅ PASSED' : '❌ FAILED');
  console.log('   Task ID:', chatData.task_id);
  console.log('   Response preview:\n' + chatData.response.slice(0, 200) + '...\n');

  // Test 4: Compliance
  res = await api.handler({
    path: '/api/compliance/analyze',
    httpMethod: 'POST',
    body: JSON.stringify({ phase: 'Foundation', standard: 'IS 456', notes: 'Soil test passed' })
  }, {});
  console.log('Test 4 (Compliance):', res.statusCode === 200 ? '✅ PASSED' : '❌ FAILED');

  // Test 5: Insurance
  res = await api.handler({
    path: '/api/insurance/analyze',
    httpMethod: 'POST',
    body: JSON.stringify({ event_type: 'Water Damage', impact: 15000, description: 'Rain damaged cement bags' })
  }, {});
  console.log('Test 5 (Insurance):', res.statusCode === 200 ? '✅ PASSED' : '❌ FAILED');

  console.log('--- All Netlify function tests completed! ---');
}

test().catch(err => {
  console.error('Test error:', err);
  process.exit(1);
});
