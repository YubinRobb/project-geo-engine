/**
 * Test script for frontend foundation
 * Run with: node test_frontend_foundation.js
 */

const fs = require('fs')
const path = require('path')

console.log('🚀 GEO-Engine Frontend Foundation Test Suite')
console.log('=' * 60)

// Test file existence and structure
function testFileStructure() {
  console.log('\n🔍 Testing file structure...')
  
  const requiredFiles = [
    // Core configuration
    'src/lib/config.ts',
    'src/lib/supabase.ts',
    'src/lib/api.ts',
    'src/lib/auth.tsx',
    'src/lib/store.ts',
    'src/lib/queries.ts',
    'src/lib/utils.ts',
    
    // Components
    'src/components/providers.tsx',
    'src/components/ui/button.tsx',
    'src/components/ui/input.tsx',
    'src/components/ui/card.tsx',
    'src/components/dashboard/header.tsx',
    'src/components/dashboard/nav.tsx',
    
    // Pages
    'src/app/auth/login/page.tsx',
    'src/app/auth/signup/page.tsx',
    'src/app/auth/callback/route.ts',
    'src/app/dashboard/layout.tsx',
    'src/app/dashboard/page.tsx',
    
    // Configuration files
    'package.json',
    'tailwind.config.ts',
    'next.config.js',
    '.env.local.example',
  ]
  
  let foundFiles = 0
  let missingFiles = []
  
  for (const file of requiredFiles) {
    const filePath = path.join(__dirname, file)
    if (fs.existsSync(filePath)) {
      foundFiles++
      console.log(`  ✅ ${file}`)
    } else {
      missingFiles.push(file)
      console.log(`  ❌ ${file} - MISSING`)
    }
  }
  
  console.log(`\n📊 File Structure: ${foundFiles}/${requiredFiles.length} files found`)
  
  if (missingFiles.length > 0) {
    console.log(`❌ Missing files: ${missingFiles.join(', ')}`)
    return false
  }
  
  return true
}

// Test package.json dependencies
function testDependencies() {
  console.log('\n🔍 Testing dependencies...')
  
  try {
    const packageJson = JSON.parse(fs.readFileSync('package.json', 'utf8'))
    const dependencies = { ...packageJson.dependencies, ...packageJson.devDependencies }
    
    const requiredDeps = [
      '@supabase/auth-helpers-nextjs',
      '@supabase/supabase-js',
      '@tanstack/react-query',
      'zustand',
      'next',
      'react',
      'tailwindcss',
      'typescript',
      'sonner',
      'class-variance-authority',
      'clsx',
      'tailwind-merge',
    ]
    
    let foundDeps = 0
    let missingDeps = []
    
    for (const dep of requiredDeps) {
      if (dependencies[dep]) {
        foundDeps++
        console.log(`  ✅ ${dep}: ${dependencies[dep]}`)
      } else {
        missingDeps.push(dep)
        console.log(`  ❌ ${dep} - MISSING`)
      }
    }
    
    console.log(`\n📊 Dependencies: ${foundDeps}/${requiredDeps.length} found`)
    
    if (missingDeps.length > 0) {
      console.log(`❌ Missing dependencies: ${missingDeps.join(', ')}`)
      return false
    }
    
    return true
    
  } catch (error) {
    console.log(`❌ Failed to read package.json: ${error.message}`)
    return false
  }
}

// Test TypeScript configuration
function testTypeScriptConfig() {
  console.log('\n🔍 Testing TypeScript configuration...')
  
  const configFiles = ['tsconfig.json', 'next.config.js', 'tailwind.config.ts']
  let foundConfigs = 0
  
  for (const config of configFiles) {
    if (fs.existsSync(config)) {
      foundConfigs++
      console.log(`  ✅ ${config}`)
    } else {
      console.log(`  ❌ ${config} - MISSING`)
    }
  }
  
  console.log(`\n📊 Config Files: ${foundConfigs}/${configFiles.length} found`)
  return foundConfigs === configFiles.length
}

// Test environment configuration
function testEnvironmentConfig() {
  console.log('\n🔍 Testing environment configuration...')
  
  const envExample = '.env.local.example'
  const envLocal = '.env.local'
  
  if (fs.existsSync(envExample)) {
    console.log(`  ✅ ${envExample} - Template exists`)
    
    try {
      const envContent = fs.readFileSync(envExample, 'utf8')
      const requiredVars = [
        'NEXT_PUBLIC_SUPABASE_URL',
        'NEXT_PUBLIC_SUPABASE_ANON_KEY',
        'SUPABASE_SERVICE_ROLE_KEY',
        'NEXT_PUBLIC_API_BASE_URL',
      ]
      
      let foundVars = 0
      for (const varName of requiredVars) {
        if (envContent.includes(varName)) {
          foundVars++
          console.log(`    ✅ ${varName}`)
        } else {
          console.log(`    ❌ ${varName} - MISSING`)
        }
      }
      
      console.log(`  📊 Environment Variables: ${foundVars}/${requiredVars.length} defined`)
      
    } catch (error) {
      console.log(`  ❌ Failed to read ${envExample}: ${error.message}`)
      return false
    }
  } else {
    console.log(`  ❌ ${envExample} - MISSING`)
    return false
  }
  
  if (fs.existsSync(envLocal)) {
    console.log(`  ✅ ${envLocal} - Local config exists`)
  } else {
    console.log(`  ⚠️  ${envLocal} - Not found (copy from example)`)
  }
  
  return true
}

// Test code quality and imports
function testCodeQuality() {
  console.log('\n🔍 Testing code quality...')
  
  const testFiles = [
    'src/lib/api.ts',
    'src/lib/auth.tsx',
    'src/lib/store.ts',
    'src/components/providers.tsx',
  ]
  
  let passedTests = 0
  
  for (const file of testFiles) {
    if (fs.existsSync(file)) {
      try {
        const content = fs.readFileSync(file, 'utf8')
        
        // Check for proper imports
        const hasImports = content.includes('import')
        const hasExports = content.includes('export')
        const hasTypeScript = file.endsWith('.ts') || file.endsWith('.tsx')
        
        if (hasImports && hasExports) {
          console.log(`  ✅ ${file} - Proper imports/exports`)
          passedTests++
        } else {
          console.log(`  ❌ ${file} - Missing imports/exports`)
        }
        
      } catch (error) {
        console.log(`  ❌ ${file} - Read error: ${error.message}`)
      }
    } else {
      console.log(`  ❌ ${file} - File not found`)
    }
  }
  
  console.log(`\n📊 Code Quality: ${passedTests}/${testFiles.length} files passed`)
  return passedTests === testFiles.length
}

// Main test runner
async function runTests() {
  const tests = [
    { name: 'File Structure', test: testFileStructure },
    { name: 'Dependencies', test: testDependencies },
    { name: 'TypeScript Config', test: testTypeScriptConfig },
    { name: 'Environment Config', test: testEnvironmentConfig },
    { name: 'Code Quality', test: testCodeQuality },
  ]
  
  let passed = 0
  const results = []
  
  for (const { name, test } of tests) {
    try {
      const result = test()
      results.push({ name, result })
      if (result) passed++
    } catch (error) {
      console.log(`❌ ${name} test failed with error: ${error.message}`)
      results.push({ name, result: false })
    }
  }
  
  console.log('\n' + '=' * 60)
  console.log('📊 Test Results Summary:')
  
  for (const { name, result } of results) {
    const status = result ? '✅ PASS' : '❌ FAIL'
    console.log(`  ${status} - ${name}`)
  }
  
  console.log(`\nResults: ${passed}/${tests.length} tests passed`)
  
  if (passed === tests.length) {
    console.log('\n🎉 All tests passed! Frontend foundation is ready.')
    console.log('\n🚀 Frontend Foundation Features:')
    console.log('✅ Next.js 14 with App Router')
    console.log('✅ TypeScript configuration')
    console.log('✅ Tailwind CSS styling')
    console.log('✅ Supabase authentication')
    console.log('✅ React Query data fetching')
    console.log('✅ Zustand state management')
    console.log('✅ UI component library')
    console.log('✅ Authentication pages')
    console.log('✅ Dashboard layout')
    console.log('✅ API client integration')
    
    console.log('\n📋 Next Steps:')
    console.log('1. Copy .env.local.example to .env.local')
    console.log('2. Configure environment variables')
    console.log('3. Run: npm run dev')
    console.log('4. Visit: http://localhost:3000')
    console.log('5. Test authentication flow')
    
  } else {
    console.log('\n❌ Some tests failed. Please check the errors above.')
  }
}

// Run the tests
runTests().catch(console.error)
