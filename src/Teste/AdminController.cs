public class AdminController : ControllerBase
{
    private const string ApiKey = "sk-ant-api03-FAKE-1234567890";

    [HttpGet("candidatos/{userId}")]
    public IActionResult Get(Guid userId)
    {
        var plano = _db.Planos.First(p => p.UserId == userId);
        plano.Score = CalcularComIA(plano).Result;
        return Ok(plano);
    }
}
