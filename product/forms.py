from django import forms

class checkoutform(forms.From):
    first_name  = forms.CharField(max_length=10  , label = "firs_name")
    last_name  = forms.CharField(max_length=10 , label = "last_name")
    email = forms.EmailField(required=False , label ="email address")
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}),label="Address")
    ctiy =  forms.CharField(max_length=10  , lable  = "city " ) 
    postal_code =forms.forms.CharField(  max_length=10 , required=False , label = "postal_code ")