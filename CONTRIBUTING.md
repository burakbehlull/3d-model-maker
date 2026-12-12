# Contributing Guide

Thank you for your interest in contributing to Universal 3D Studio!

## Development Workflow

### Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch
4. Make your changes
5. Test thoroughly
6. Submit a pull request

### Branch Naming

Use descriptive branch names:
- `feature/prompt-to-3d-integration`
- `fix/job-queue-memory-leak`
- `docs/api-endpoints`
- `refactor/hardware-detection`

### Commit Messages

Follow conventional commits:
```
feat: add Point-E model integration
fix: resolve CORS issue in production
docs: update API documentation
refactor: simplify job queue logic
test: add hardware detection tests
```

## Project Structure

```
universal-3d-studio/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── api/         # REST API endpoints
│   │   ├── core/        # Business logic
│   │   ├── engines/     # 3D generation engines
│   │   └── models/      # Data models
│   └── requirements.txt
├── frontend/            # React TypeScript frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/       # Custom hooks
│   │   ├── lib/         # Utilities & API client
│   │   └── types/       # TypeScript definitions
│   └── package.json
├── desktop-tauri/       # Tauri desktop wrapper
│   ├── src-tauri/       # Rust backend
│   └── src/             # Points to frontend
└── storage/             # Local data (gitignored)
```

## Coding Standards

### TypeScript/JavaScript

- Use TypeScript strict mode
- Follow ESLint rules
- Use functional components with hooks
- Add proper type annotations
- Document complex logic

```typescript
// Good
interface JobProps {
  job: Job;
  onCancel: () => void;
}

export function JobCard({ job, onCancel }: JobProps) {
  // Implementation
}

// Bad
export function JobCard(props: any) {
  // Implementation
}
```

### Python

- Follow PEP 8
- Use type hints
- Write docstrings for public functions
- Use async/await for I/O operations

```python
# Good
async def generate(
    self,
    params: JobParameters,
    progress_callback: Optional[Callable[[float, str], None]] = None
) -> JobResult:
    """
    Generate a 3D model based on parameters.
    
    Args:
        params: Job parameters
        progress_callback: Optional progress callback
        
    Returns:
        JobResult with output file and metadata
    """
    pass

# Bad
def generate(self, params):
    pass
```

### Rust

- Follow Rust naming conventions
- Use clippy for linting
- Document public APIs
- Handle errors properly

## Testing

### Backend Tests

```bash
cd backend
pytest
```

Add tests in `backend/tests/`:
```python
def test_hardware_detection():
    info = hardware_detector.get_hardware_info()
    assert info.cpu_count > 0
    assert info.total_memory > 0
```

### Frontend Tests

```bash
cd frontend
npm test
```

Add tests alongside components:
```typescript
import { render, screen } from '@testing-library/react';
import { JobPanel } from './JobPanel';

test('renders job panel', () => {
  render(<JobPanel />);
  expect(screen.getByText(/jobs/i)).toBeInTheDocument();
});
```

## Adding Features

### New 3D Engine

1. Create engine file: `backend/app/engines/my_engine.py`
2. Extend `BaseEngine`
3. Implement required methods
4. Register in `__init__.py`
5. Add tests
6. Update documentation

### New API Endpoint

1. Add to appropriate router: `backend/app/api/v1/`
2. Define Pydantic models
3. Add error handling
4. Update OpenAPI docs
5. Test with Swagger UI

### New Frontend Component

1. Create component: `frontend/src/components/MyComponent.tsx`
2. Add TypeScript types
3. Style with Tailwind
4. Export and use in App
5. Add to README if public-facing

### New Tauri Command

1. Add to `desktop-tauri/src-tauri/src/main.rs`
2. Implement function with `#[tauri::command]`
3. Add to `invoke_handler!`
4. Document usage

## Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No console errors or warnings
- [ ] Builds successfully

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing performed

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
```

## Code Review

### As a Reviewer

- Be constructive and respectful
- Check for edge cases
- Verify tests cover changes
- Look for potential bugs
- Suggest improvements

### As an Author

- Respond to all comments
- Make requested changes
- Explain design decisions
- Keep PR focused and small

## Architecture Decisions

### Adding Dependencies

- Justify why the dependency is needed
- Check bundle size impact (frontend)
- Verify license compatibility
- Document in package.json

### Database Integration

Currently in-memory. To add persistence:
1. Choose DB: SQLite (simple) or PostgreSQL (production)
2. Add SQLAlchemy/Prisma
3. Create migrations
4. Update job queue implementation

### Authentication

Future feature. Consider:
- JWT tokens
- OAuth2 providers
- Role-based access control
- API key management

## Performance Guidelines

### Frontend

- Lazy load components
- Optimize re-renders
- Use React Query for caching
- Compress images
- Code split routes

### Backend

- Use async/await
- Pool database connections
- Cache expensive operations
- Monitor memory usage
- Profile with cProfile

### 3D Rendering

- Level of detail (LOD)
- Frustum culling
- Texture compression
- Instanced rendering

## Security

### Best Practices

- Validate all inputs
- Sanitize file uploads
- Use HTTPS in production
- Secure API endpoints
- Rate limit requests
- Keep dependencies updated

### Reporting Issues

For security issues:
- **DO NOT** open public issues
- Email maintainers directly
- Include detailed reproduction steps

## Documentation

### README Updates

Update README.md when:
- Adding features
- Changing setup process
- New dependencies
- Changed architecture

### API Documentation

- OpenAPI specs auto-generated
- Add docstrings to endpoints
- Include examples
- Document error responses

### Code Comments

```typescript
// Good: Explain WHY, not WHAT
// Use polling instead of WebSocket to support firewall-restricted networks
setInterval(fetchJobs, 2000);

// Bad: States the obvious
// Set interval to 2000
setInterval(fetchJobs, 2000);
```

## Community

### Getting Help

- Open a discussion
- Ask in issues
- Check existing docs

### Helping Others

- Answer questions
- Review PRs
- Improve documentation
- Report bugs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
