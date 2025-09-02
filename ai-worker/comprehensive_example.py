#!/usr/bin/env python3
"""
Comprehensive example usage of the Imprintly AI Worker
Demonstrates all major features including article generation, revision, and content matrix creation
"""

import asyncio
import json
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.llm_client import DeepSeekClient

async def example_article_generation():
    """Example 1: Generate article draft"""
    print("\n📝 Example 1: Generating Article Draft")
    print("-" * 40)
    
    client = DeepSeekClient()
    
    try:
        result = await client.generate_article_draft(
            project_name="Tech Innovation Blog",
            content_pillars=["AI Technology", "Software Development", "Future Trends"],
            article_title="The Rise of AI-Powered Development Tools",
            target_audience="Software developers and tech enthusiasts",
            brand_voice="Technical but accessible"
        )
        
        print(f"✅ Article generated successfully!")
        print(f"📊 Word count: {result['word_count']}")
        print(f"🏷️ Content pillar: {result['pillar']}")
        print(f"📝 Meta description: {result['meta_description']}")
        print(f"📄 Content preview:\n{result['content'][:300]}...\n")
        
        return result
        
    except Exception as e:
        print(f"❌ Error generating article: {e}")
        return None

async def example_content_revision():
    """Example 2: Revise content"""
    print("\n✏️ Example 2: Revising Content")
    print("-" * 40)
    
    client = DeepSeekClient()
    
    original_content = """# AI in Software Development

Artificial Intelligence is changing how we write code. AI tools can help developers write better code faster.

## Benefits
- Faster development
- Fewer bugs
- Better code quality

AI is the future of programming."""
    
    revision_feedback = "Make it more detailed, add specific examples of AI tools like GitHub Copilot and ChatGPT, include a section about potential challenges and limitations, and add practical tips for developers."
    
    try:
        revised_content = await client.revise_article(
            original_content=original_content,
            revision_feedback=revision_feedback,
            article_title="AI in Software Development",
            content_pillars=["AI Technology", "Software Development"]
        )
        
        print(f"✅ Content revised successfully!")
        print(f"📄 Revised content preview:\n{revised_content[:500]}...\n")
        
        return revised_content
        
    except Exception as e:
        print(f"❌ Error revising content: {e}")
        return None

async def example_content_matrix():
    """Example 3: Generate content matrix"""
    print("\n📋 Example 3: Generating Content Matrix")
    print("-" * 40)
    
    client = DeepSeekClient()
    
    matrix_prompt = """Generate a comprehensive content matrix for a "Digital Marketing Agency" project.

Content Pillars: SEO, Social Media Marketing, Content Strategy, PPC Advertising
Target Audience: Small business owners and marketing managers

Create 10 article titles that:
1. Cover all content pillars evenly
2. Are SEO-optimized and engaging
3. Address different aspects of each pillar
4. Appeal to the target audience
5. Are suitable for AI-optimized content (GEO)

Format your response as a JSON array of objects with this structure:
[
  {
    "title": "Article Title Here",
    "pillar": "Content Pillar Name",
    "description": "Brief description of what the article will cover",
    "priority": "high|medium|low"
  }
]"""

    system_prompt = "You are an expert content strategist specializing in creating comprehensive content matrices for digital marketing."
    
    try:
        response = await client.generate_content(system_prompt, matrix_prompt)
        
        # Try to parse as JSON
        try:
            matrix_items = json.loads(response)
            print(f"✅ Content matrix generated successfully!")
            print(f"📊 Generated {len(matrix_items)} content ideas")
            
            # Display first few items
            for i, item in enumerate(matrix_items[:3]):
                print(f"\n{i+1}. {item.get('title', 'Untitled')}")
                print(f"   Pillar: {item.get('pillar', 'Unknown')}")
                print(f"   Priority: {item.get('priority', 'medium')}")
                print(f"   Description: {item.get('description', 'No description')[:100]}...")
            
            if len(matrix_items) > 3:
                print(f"\n... and {len(matrix_items) - 3} more items")
                
        except json.JSONDecodeError:
            print(f"✅ Content matrix generated (raw format):")
            print(f"📄 Response preview:\n{response[:400]}...")
        
        return response
        
    except Exception as e:
        print(f"❌ Error generating content matrix: {e}")
        return None

async def example_title_generation():
    """Example 4: Generate optimized titles"""
    print("\n🏷️ Example 4: Generating SEO-Optimized Titles")
    print("-" * 40)
    
    client = DeepSeekClient()
    
    title_prompt = """Generate 5 compelling, SEO-optimized article titles for the topic: "Email Marketing Automation"

Content Pillar: Digital Marketing
Target Audience: Small business owners

Requirements:
1. Titles should be engaging and click-worthy
2. Optimized for search engines and AI discovery
3. Between 40-60 characters for optimal SEO
4. Include relevant keywords naturally
5. Appeal to small business owners

Format your response as a JSON array of strings:
["Title 1", "Title 2", "Title 3", "Title 4", "Title 5"]"""

    system_prompt = "You are an expert SEO copywriter specializing in creating compelling, search-optimized titles."
    
    try:
        response = await client.generate_content(system_prompt, title_prompt)
        
        # Try to parse as JSON
        try:
            titles = json.loads(response)
            print(f"✅ Titles generated successfully!")
            
            for i, title in enumerate(titles, 1):
                char_count = len(title)
                seo_status = "✅" if 40 <= char_count <= 60 else "⚠️"
                print(f"{i}. {title} ({char_count} chars) {seo_status}")
                
        except json.JSONDecodeError:
            print(f"✅ Titles generated (raw format):")
            print(f"📄 Response:\n{response}")
        
        return response
        
    except Exception as e:
        print(f"❌ Error generating titles: {e}")
        return None

async def main():
    """Run all examples"""
    print("🚀 Imprintly AI Worker Comprehensive Examples")
    print("=" * 60)
    print("This script demonstrates the AI Worker's capabilities")
    print("using the DeepSeek API for content generation.")
    print("=" * 60)
    
    examples = [
        ("Article Generation", example_article_generation),
        ("Content Revision", example_content_revision),
        ("Content Matrix", example_content_matrix),
        ("Title Generation", example_title_generation),
    ]
    
    results = []
    
    for example_name, example_func in examples:
        try:
            result = await example_func()
            results.append((example_name, result is not None))
        except Exception as e:
            print(f"❌ {example_name} example failed: {e}")
            results.append((example_name, False))
    
    print("\n" + "=" * 60)
    print("📊 Examples Summary:")
    print("=" * 60)
    
    for example_name, success in results:
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{status} {example_name}")
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\n🎯 {successful}/{total} examples completed successfully")
    
    if successful == total:
        print("🎉 All examples completed! The AI Worker is functioning correctly.")
    else:
        print("⚠️ Some examples failed. Check your DeepSeek API configuration.")

if __name__ == "__main__":
    asyncio.run(main())
