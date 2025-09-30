# Deployment Guide

This guide provides instructions for deploying the Nutrition Disorder Specialist Bot to various platforms.

## Prerequisites

- Python 3.11+
- Docker (for containerized deployment)
- Required API keys (OpenAI, Groq, Mem0)

## Local Development

### 1. Clone and Setup

```bash
git clone <repository-url>
cd nutrition-disorder-specialist
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy environment template
cp config/env_template .env

# Edit .env with your API keys
nano .env
```

### 4. Create Configuration

```bash
# Copy config template
cp config/config_template.json config/config.json

# Edit config.json with your settings
nano config/config.json
```

### 5. Run the Application

```bash
streamlit run src/app.py
```

## Docker Deployment

### 1. Build Docker Image

```bash
docker build -t nutrition-disorder-specialist .
```

### 2. Run Container

```bash
docker run -p 7860:7860 \
  -e OPENAI_API_KEY=your_key \
  -e GROQ_API_KEY=your_key \
  -e MEM0_API_KEY=your_key \
  nutrition-disorder-specialist
```

## Hugging Face Spaces Deployment

### 1. Create Hugging Face Space

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces)
2. Create a new Space
3. Choose "Docker" as the SDK

### 2. Upload Files

Upload the following files to your Space:
- `Dockerfile`
- `requirements.txt`
- `src/` directory
- `config/` directory

### 3. Configure Secrets

In your Hugging Face Space settings, add the following secrets:
- `OPENAI_API_KEY`
- `GROQ_API_KEY`
- `MEM0_API_KEY`

### 4. Deploy

The Space will automatically build and deploy your application.

## Environment Variables

### Required Variables

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_API_BASE=your_openai_base_url
GROQ_API_KEY=your_groq_api_key
MEM0_API_KEY=your_mem0_api_key
```

### Optional Variables

```env
LOG_LEVEL=INFO
MAX_ITERATIONS=2
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## Configuration File

The `config/config.json` file should contain:

```json
{
  "API_KEY": "your_openai_api_key",
  "OPENAI_API_BASE": "your_openai_base_url",
  "MODEL": "gpt-4o-mini",
  "TEMPERATURE": 0,
  "EMBEDDING_MODEL": "text-embedding-ada-002",
  "MAX_TOKENS": 1000,
  "CHUNK_SIZE": 1000,
  "CHUNK_OVERLAP": 200,
  "MAX_ITERATIONS": 2
}
```

## Health Checks

The application includes health check endpoints:

- **Overall Health**: Check if all components are working
- **Component Status**: Individual component health status
- **Memory Status**: Memory system status
- **Safety Guard**: Safety system status

## Monitoring

### Logs

The application logs important events:
- Query processing
- Safety checks
- Memory operations
- Error conditions

### Metrics

Key metrics to monitor:
- Response time
- Query success rate
- Safety check failures
- Memory usage

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify API keys are correctly set
   - Check API key permissions
   - Ensure API quotas are not exceeded

2. **Memory Issues**
   - Check Mem0 API connectivity
   - Verify memory storage permissions
   - Monitor memory usage

3. **Safety Guard Issues**
   - Verify Groq API connectivity
   - Check Llama Guard model availability
   - Monitor safety check performance

### Debug Mode

Enable debug logging:

```env
LOG_LEVEL=DEBUG
```

## Scaling

### Horizontal Scaling

For high-traffic deployments:
1. Use load balancer
2. Deploy multiple instances
3. Use shared memory storage
4. Implement caching

### Vertical Scaling

For better performance:
1. Increase memory allocation
2. Use faster CPU instances
3. Optimize model parameters
4. Implement response caching

## Security Considerations

1. **API Key Security**
   - Use environment variables
   - Never commit keys to repository
   - Rotate keys regularly

2. **Input Validation**
   - Safety guardrails are enabled
   - Input sanitization
   - Rate limiting

3. **Data Privacy**
   - Memory storage is encrypted
   - No persistent user data
   - GDPR compliance

## Performance Optimization

1. **Response Time**
   - Use faster models
   - Implement caching
   - Optimize queries

2. **Memory Usage**
   - Monitor memory consumption
   - Implement cleanup routines
   - Use efficient data structures

3. **Cost Optimization**
   - Use appropriate model sizes
   - Implement request batching
   - Monitor API usage

## Backup and Recovery

1. **Configuration Backup**
   - Backup config files
   - Version control changes
   - Document configurations

2. **Data Backup**
   - Backup vector databases
   - Export conversation data
   - Regular backups

## Updates and Maintenance

1. **Regular Updates**
   - Update dependencies
   - Security patches
   - Feature updates

2. **Monitoring**
   - Health checks
   - Performance metrics
   - Error tracking

3. **Testing**
   - Unit tests
   - Integration tests
   - Load testing

